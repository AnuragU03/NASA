import logging
import os
import json
from datetime import datetime
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import openai
from backend.config import CHROMA_DB_PATH, OPENAI_API_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import chromadb
    HAS_CHROMA = True
except ImportError:
    HAS_CHROMA = False
    logger.warning("ChromaDB not found. RAG features will be limited.")

class RAGSystem:
    def __init__(self):
        if HAS_CHROMA:
            try:
                self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
                self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
                self.collection = self.client.get_or_create_collection(
                    name="air_quality_data",
                    metadata={"hnsw:space": "cosine"}
                )
            except Exception as e:
                logger.error(f"Failed to initialize ChromaDB: {e}")
                self.client = None
                self.collection = None
        else:
            self.client = None
            self.collection = None

        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
        else:
            logger.warning("OPENAI_API_KEY not found. LLM features will be limited.")
    
    def add_dataset_to_rag(self, city_name, dataset_path):
        """Add dataset to RAG system"""
        if not self.collection:
            logger.warning("ChromaDB not available. Skipping dataset addition.")
            return

        try:
            df = pd.read_csv(dataset_path)
            
            documents = []
            metadatas = []
            ids = []
            
            for idx, row in df.iterrows():
                # Create document text
                doc_text = f"""
                City: {row['city']}
                Timestamp: {row['timestamp']}
                Pollutant: {row['parameter']}
                Value: {row['value']} μg/m³
                Location: {row.get('latitude', 'N/A')}, {row.get('longitude', 'N/A')}
                Satellite NO2: {row.get('sat_NO2', 'N/A')}
                Satellite O3: {row.get('sat_O3', 'N/A')}
                Temperature: {row.get('sat_temperature_2m', 'N/A')}
                Wind Speed: {row.get('sat_wind_speed', 'N/A')}
                """
                
                documents.append(doc_text)
                
                # Create metadata
                metadata = {
                    'city': str(row['city']),
                    'timestamp': str(row['timestamp']),
                    'parameter': str(row['parameter']),
                    'value': float(row['value']) if pd.notna(row['value']) else 0.0,
                    'source': 'ground_station'
                }
                metadatas.append(metadata)
                
                # Create unique ID
                ids.append(f"{city_name}_{idx}_{row['timestamp']}")
            
            # Add to collection in batches
            batch_size = 100
            for i in range(0, len(documents), batch_size):
                batch_docs = documents[i:i+batch_size]
                batch_metas = metadatas[i:i+batch_size]
                batch_ids = ids[i:i+batch_size]
                
                self.collection.add(
                    documents=batch_docs,
                    metadatas=batch_metas,
                    ids=batch_ids
                )
            
            logger.info(f"Added {len(documents)} records to RAG system for {city_name}")
        except Exception as e:
            logger.error(f"Failed to add dataset to RAG: {e}")
    
    def query_similar_conditions(self, city, pollutant, current_conditions, n_results=5):
        """Query similar historical conditions"""
        if not self.collection:
            return {'documents': [[]]}

        query_text = f"""
        City: {city}
        Pollutant: {pollutant}
        Current conditions: {current_conditions}
        """
        
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where={
                    "city": city,
                    "parameter": pollutant
                }
            )
            return results
        except Exception as e:
            logger.error(f"Error querying RAG: {e}")
            return {'documents': [[]]}
    
    def generate_insights(self, city, pollutant, current_data):
        """Generate insights using OpenAI and RAG context"""
        
        # 1. Retrieve Context
        results = self.query_similar_conditions(city, pollutant, str(current_data))
        context_docs = results['documents'][0] if results['documents'] else []
        context_str = "\n\n".join(context_docs[:3]) # Use top 3 similar situations
        
        # 2. Construct Prompt
        prompt = f"""
        You are an expert environmental scientist and air quality analyst.
        
        Current Situation for {city}:
        Pollutant: {pollutant}
        Data: {json.dumps(current_data, indent=2)}
        
        Historical Context (Similar Past Situations):
        {context_str}
        
        Based on the current data and historical trends, provide a professional analysis.
        Include:
        1. Assessment of current air quality.
        2. Comparison with historical patterns (is this unusual?).
        3. Potential sources or causes based on the data (e.g., traffic, industrial, weather).
        4. Health recommendations for the public.
        
        Keep the tone professional yet accessible.
        """
        
        if not OPENAI_API_KEY:
            return "OpenAI API Key missing. Returning rule-based insights: " + self._rule_based_insights(city, pollutant)

        try:
            client = openai.OpenAI(api_key=OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful air quality expert."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API failed: {e}")
            return "Error generating AI insights. " + self._rule_based_insights(city, pollutant)

    def _rule_based_insights(self, city, pollutant):
        """Fallback rule-based insights"""
        return f"Analysis currently unavailable for {city} regarding {pollutant}."
