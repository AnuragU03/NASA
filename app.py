import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import folium
from streamlit_folium import st_folium
from data_collector import DataCollector
from model_trainer import ModelTrainer
from rag_system import RAGSystem
from config import CITIES, POLLUTANTS
import os

# Page config
st.set_page_config(
    page_title="Air Quality Forecaster",
    page_icon="🌍",
    layout="wide"
)

# Initialize components
@st.cache_resource
def init_components():
    return DataCollector(), ModelTrainer(), RAGSystem()

collector, trainer, rag = init_components()

# Sidebar
st.sidebar.title("🌍 Air Quality Forecaster")
st.sidebar.markdown("NASA TEMPO Data Integration")

# City selection
selected_city = st.sidebar.selectbox("Select City", list(CITIES.keys()))
selected_pollutant = st.sidebar.selectbox("Select Pollutant", POLLUTANTS)

# Main interface
st.title(f"Air Quality Forecast - {selected_city}")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Current Data", "🔮 Forecast", "📈 Historical Trends", "🤖 AI Insights"])

with tab1:
    st.header("Current Air Quality Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Collect Latest Data"):
            with st.spinner("Collecting satellite and ground station data..."):
                try:
                    dataset = collector.create_dataset(selected_city, days_back=7)
                    if not dataset.empty:
                        filename = collector.save_dataset(selected_city, dataset)
                        rag.add_dataset_to_rag(selected_city, filename)
                        st.success(f"Data collected! {len(dataset)} records")
                        
                        # Display recent data
                        st.subheader("Recent Measurements")
                        recent_data = dataset.tail(10)
                        st.dataframe(recent_data[['timestamp', 'parameter', 'value', 'latitude', 'longitude']])
                        
                    else:
                        st.warning("No data available for this city")
                except Exception as e:
                    st.error(f"Error collecting data: {e}")
    
    with col2:
        # Map visualization
        st.subheader("City Location")
        city_coords = CITIES[selected_city]['coords']
        
        m = folium.Map(location=[city_coords[1], city_coords[0]], zoom_start=10)
        folium.Marker(
            [city_coords[1], city_coords[0]],
            popup=selected_city,
            tooltip=f"Monitoring {selected_city}"
        ).add_to(m)
        
        st_folium(m, width=400, height=300)

with tab2:
    st.header("Air Quality Forecast")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Generate Forecast"):
            with st.spinner("Generating forecast..."):
                try:
                    # Check if model exists
                    dataset_path = f"data/{selected_city.replace(' ', '_')}_dataset.csv"
                    
                    if os.path.exists(dataset_path):
                        # Train model if needed
                        model_result = trainer.train_model(selected_city, selected_pollutant, dataset_path)
                        
                        if model_result:
                            model, r2, rmse = model_result
                            
                            # Generate mock forecast (in real implementation, use current satellite data)
                            forecast_hours = 24
                            current_time = datetime.now()
                            
                            forecast_data = []
                            base_value = 25.0  # Mock base value
                            
                            for hour in range(forecast_hours):
                                timestamp = current_time + timedelta(hours=hour)
                                # Mock prediction with some variation
                                predicted_value = base_value + np.random.normal(0, 5)
                                
                                forecast_data.append({
                                    'timestamp': timestamp,
                                    'predicted_value': max(0, predicted_value),
                                    'confidence_lower': max(0, predicted_value - 10),
                                    'confidence_upper': predicted_value + 10
                                })
                            
                            forecast_df = pd.DataFrame(forecast_data)
                            
                            # Display metrics
                            st.metric("Model R² Score", f"{r2:.3f}")
                            st.metric("Model RMSE", f"{rmse:.2f}")
                            
                            # Plot forecast
                            fig = go.Figure()
                            
                            fig.add_trace(go.Scatter(
                                x=forecast_df['timestamp'],
                                y=forecast_df['predicted_value'],
                                mode='lines+markers',
                                name='Predicted',
                                line=dict(color='blue')
                            ))
                            
                            fig.add_trace(go.Scatter(
                                x=forecast_df['timestamp'],
                                y=forecast_df['confidence_upper'],
                                fill=None,
                                mode='lines',
                                line_color='rgba(0,100,80,0)',
                                showlegend=False
                            ))
                            
                            fig.add_trace(go.Scatter(
                                x=forecast_df['timestamp'],
                                y=forecast_df['confidence_lower'],
                                fill='tonexty',
                                mode='lines',
                                line_color='rgba(0,100,80,0)',
                                name='Confidence Interval'
                            ))
                            
                            fig.update_layout(
                                title=f"{selected_pollutant} Forecast - {selected_city}",
                                xaxis_title="Time",
                                yaxis_title=f"{selected_pollutant} (μg/m³)"
                            )
                            
                            st.plotly_chart(fig, use_container_width=True)
                            
                        else:
                            st.error("Could not train model - insufficient data")
                    else:
                        st.warning("No dataset found. Please collect data first.")
                        
                except Exception as e:
                    st.error(f"Error generating forecast: {e}")
    
    with col2:
        st.subheader("Health Advisory")
        
        # Mock health advisory based on predicted values
        avg_prediction = 25.0  # This would come from actual forecast
        
        if avg_prediction <= 12:
            st.success("🟢 Good - Air quality is satisfactory")
        elif avg_prediction <= 35:
            st.warning("🟡 Moderate - Acceptable for most people")
        elif avg_prediction <= 55:
            st.warning("🟠 Unhealthy for Sensitive Groups")
        else:
            st.error("🔴 Unhealthy - Everyone may experience health effects")

with tab3:
    st.header("Historical Trends")
    
    # Get historical data from RAG system
    historical_df = rag.get_historical_trends(selected_city, selected_pollutant)
    
    if not historical_df.empty:
        # Time series plot
        fig = px.line(
            historical_df, 
            x='timestamp', 
            y='value',
            title=f"Historical {selected_pollutant} Levels - {selected_city}"
        )
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title=f"{selected_pollutant} (μg/m³)"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Average", f"{historical_df['value'].mean():.2f}")
        with col2:
            st.metric("Maximum", f"{historical_df['value'].max():.2f}")
        with col3:
            st.metric("Minimum", f"{historical_df['value'].min():.2f}")
        with col4:
            st.metric("Std Dev", f"{historical_df['value'].std():.2f}")
            
    else:
        st.info("No historical data available. Please collect data first.")

with tab4:
    st.header("AI-Powered Insights")
    
    if st.button("Generate AI Insights"):
        with st.spinner("Analyzing data with AI..."):
            insights = rag.generate_insights(selected_city, selected_pollutant)
            st.write(insights)
            
            # Query similar conditions
            similar_conditions = rag.query_similar_conditions(
                selected_city, 
                selected_pollutant, 
                "current weather conditions"
            )
            
            if similar_conditions['documents'][0]:
                st.subheader("Similar Historical Conditions")
                for i, doc in enumerate(similar_conditions['documents'][0][:3]):
                    with st.expander(f"Similar Condition {i+1}"):
                        st.write(doc)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**Data Sources:**")
st.sidebar.markdown("• NASA TEMPO Mission")
st.sidebar.markdown("• Sentinel-5P")
st.sidebar.markdown("• OpenAQ Network")
st.sidebar.markdown("• ERA5 Meteorological Data")