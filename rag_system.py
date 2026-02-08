import chromadb
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import json
from datetime import datetime
from config import CHROMA_DB_PATH
import os

class RAGSystem:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.collection = self.client.get_or_create_collection(
            name="air_quality_data",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_dataset_to_rag(self, city_name, dataset_path):
        """Add dataset to RAG system"""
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
        
        print(f"Added {len(documents)} records to RAG system for {city_name}")
    
    def query_similar_conditions(self, city, pollutant, current_conditions, n_results=5):
        """Query similar historical conditions"""
        query_text = f"""
        City: {city}
        Pollutant: {pollutant}
        Current conditions: {current_conditions}
        """
        
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where={
                "city": city,
                "parameter": pollutant
            }
        )
        
        return results
    
    def get_historical_trends(self, city, pollutant, days=30):
        """Get historical trends for analysis"""
        results = self.collection.query(
            query_texts=[f"City: {city} Pollutant: {pollutant}"],
            n_results=1000,
            where={
                "city": city,
                "parameter": pollutant
            }
        )
        
        # Convert to DataFrame for analysis
        data = []
        for i, metadata in enumerate(results['metadatas'][0]):
            data.append({
                'timestamp': metadata['timestamp'],
                'value': metadata['value'],
                'city': metadata['city'],
                'parameter': metadata['parameter']
            })
        
        df = pd.DataFrame(data)
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
        
        return df
    
    def generate_insights(self, city, pollutant):
        """Generate insights from historical data"""
        df = self.get_historical_trends(city, pollutant)
        
        if df.empty:
            return "No historical data available"
        
        insights = []
        
        # Basic statistics
        mean_val = df['value'].mean()
        max_val = df['value'].max()
        min_val = df['value'].min()
        
        insights.append(f"Average {pollutant} level: {mean_val:.2f} μg/m³")
        insights.append(f"Maximum recorded: {max_val:.2f} μg/m³")
        insights.append(f"Minimum recorded: {min_val:.2f} μg/m³")
        
        # Trend analysis
        if len(df) > 1:
            recent_avg = df.tail(7)['value'].mean()
            older_avg = df.head(7)['value'].mean()
            
            if recent_avg > older_avg * 1.1:
                insights.append("Recent trend: Increasing pollution levels")
            elif recent_avg < older_avg * 0.9:
                insights.append("Recent trend: Decreasing pollution levels")
            else:
                insights.append("Recent trend: Stable pollution levels")
        
        return "\n".join(insights)
    
    def update_with_new_data(self, city_name, new_data):
        """Update RAG system with new real-time data"""
        timestamp = datetime.now().isoformat()
        
        doc_text = f"""
        City: {city_name}
        Timestamp: {timestamp}
        Real-time update: {json.dumps(new_data)}
        """
        
        metadata = {
            'city': city_name,
            'timestamp': timestamp,
            'source': 'real_time',
            'data_type': 'prediction'
        }
        
        self.collection.add(
            documents=[doc_text],
            metadatas=[metadata],
            ids=[f"{city_name}_realtime_{timestamp}"]
        )