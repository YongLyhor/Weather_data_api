import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# Page configuration
st.set_page_config(
    page_title="🌤️ Weather Data Dashboard",
    page_icon="🌤️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Database connection function
@st.cache_data(ttl=60)  # Cache for only 1 minute for near real-time data
def get_weather_data(limit=1000):
    try:
        conn = psycopg2.connect(
            host="db",
            port="5432",
            database="weather_data_db", 
            user="postgres",
            password="db_password"
        )
        
        query = f"""
        SELECT 
            id, city, temperature, weather_descriptions,
            wind_speed, time, inserted_at, utc_offset
        FROM weather_data.weather
        ORDER BY time DESC
        LIMIT {limit}
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Convert time columns to datetime
        if 'time' in df.columns:
            df['time'] = pd.to_datetime(df['time'])
        if 'inserted_at' in df.columns:
            df['inserted_at'] = pd.to_datetime(df['inserted_at'])
            
        return df
    except Exception as e:
        st.error(f"❌ Database connection error: {e}")
        return pd.DataFrame()

# Main dashboard function
def main():
    # Header
    st.markdown('<h1 class="main-header">🌤️ Weather Data Interactive Dashboard</h1>', unsafe_allow_html=True)
    
    # Real-time controls at the top
    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
    with col1:
        st.markdown("**Real-time weather analytics with interactive visualizations**")
    with col2:
        refresh_interval = st.selectbox("🔄 Refresh", [30, 60, 120, 300], index=1, format_func=lambda x: f"{x}s")
    with col3:
        auto_refresh = st.checkbox("Auto-refresh", value=False)
    with col4:
        if st.button("⚡ Refresh Now", type="primary"):
            st.cache_data.clear()
            st.rerun()
    
    # Auto-refresh mechanism using JavaScript
    if auto_refresh:
        st.markdown(f"""
        <script>
        setTimeout(function(){{
            window.parent.location.reload();
        }}, {refresh_interval * 1000});
        </script>
        """, unsafe_allow_html=True)
        st.success(f"🔄 Auto-refresh enabled: {refresh_interval} seconds")
    
    # Load data
    with st.spinner("Loading latest weather data..."):
        df = get_weather_data()
    
    # Show data freshness
    current_time = datetime.now()
    if not df.empty and 'inserted_at' in df.columns:
        latest_data = df['inserted_at'].max()
        time_diff = current_time - latest_data
        freshness = f"{int(time_diff.total_seconds())} seconds ago" if time_diff.total_seconds() < 60 else f"{int(time_diff.total_seconds()/60)} minutes ago"
        
        col1, col2 = st.columns(2)
        with col1:
            st.success(f"📊 Latest data: {latest_data.strftime('%Y-%m-%d %H:%M:%S')} ({freshness})")
        with col2:
            st.info(f"📈 Total records: {len(df):,}")
    
    if df.empty:
        st.warning("⚠️ No weather data available. Please check your database connection.")
        return
    
    # Sidebar for filters and controls
    st.sidebar.header("🎛️ Dashboard Controls")
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()
    
    # City filter
    cities = ['All Cities'] + sorted(df['city'].unique().tolist())
    selected_city = st.sidebar.selectbox("🏙️ Select City", cities)
    
    # Temperature range filter
    temp_min = float(df['temperature'].min())
    temp_max = float(df['temperature'].max())
    
    # Handle edge case where all temperatures are the same
    if temp_min == temp_max:
        temp_min -= 5.0  # Subtract 5 degrees for range
        temp_max += 5.0  # Add 5 degrees for range
        st.sidebar.info(f"ℹ️ All temperatures are {df['temperature'].iloc[0]:.1f}°C")
        temp_range = (float(df['temperature'].min()), float(df['temperature'].max()))
    else:
        temp_range = st.sidebar.slider(
            "🌡️ Temperature Range (°C)",
            temp_min,
            temp_max,
            (temp_min, temp_max)
        )
    
    # Date range filter
    if 'time' in df.columns and not df['time'].isna().all():
        min_date = df['time'].min().date()
        max_date = df['time'].max().date()
        
        date_range = st.sidebar.date_input(
            "📅 Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
    
    # Apply filters
    filtered_df = df.copy()
    
    if selected_city != 'All Cities':
        filtered_df = filtered_df[filtered_df['city'] == selected_city]
    
    # Apply temperature filter only if we have a valid range
    if len(temp_range) == 2 and not pd.isna(temp_range[0]) and not pd.isna(temp_range[1]):
        filtered_df = filtered_df[
            (filtered_df['temperature'] >= temp_range[0]) & 
            (filtered_df['temperature'] <= temp_range[1])
        ]
    
    # Key Performance Indicators
    st.subheader("📊 Key Metrics")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "📈 Total Records", 
            f"{len(filtered_df):,}",
            delta=f"{len(filtered_df) - len(df)}" if selected_city != 'All Cities' else None
        )
    
    with col2:
        avg_temp = filtered_df['temperature'].mean() if not filtered_df.empty and 'temperature' in filtered_df.columns else 0
        st.metric("🌡️ Avg Temperature", f"{avg_temp:.1f}°C")
    
    with col3:
        max_temp = filtered_df['temperature'].max() if not filtered_df.empty and 'temperature' in filtered_df.columns else 0
        st.metric("🔥 Max Temperature", f"{max_temp:.1f}°C")
    
    with col4:
        avg_wind = filtered_df['wind_speed'].mean() if not filtered_df.empty and 'wind_speed' in filtered_df.columns else 0
        st.metric("💨 Avg Wind Speed", f"{avg_wind:.1f} km/h")
    
    with col5:
        cities_count = filtered_df['city'].nunique() if not filtered_df.empty and 'city' in filtered_df.columns else 0
        st.metric("🏙️ Cities", cities_count)
    
    if filtered_df.empty:
        st.warning("No data matches your filter criteria.")
        return
    
    # Main visualizations
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Time Series", "📊 Distributions", "🗺️ City Analysis", "📋 Data Table"])
    
    with tab1:
        st.subheader("🕒 Temperature Trends Over Time")
        
        # Temperature line chart
        if 'time' in filtered_df.columns:
            fig_temp = px.line(
                filtered_df.tail(200),
                x='time',
                y='temperature', 
                color='city',
                title="Temperature Trends",
                labels={'temperature': 'Temperature (°C)', 'time': 'Time'}
            )
            fig_temp.update_layout(height=400)
            st.plotly_chart(fig_temp, use_container_width=True)
            
            # Wind speed over time
            fig_wind = px.line(
                filtered_df.tail(200),
                x='time',
                y='wind_speed',
                color='city', 
                title="Wind Speed Over Time",
                labels={'wind_speed': 'Wind Speed (km/h)', 'time': 'Time'}
            )
            fig_wind.update_layout(height=400)
            st.plotly_chart(fig_wind, use_container_width=True)
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🌡️ Temperature Distribution")
            fig_hist_temp = px.histogram(
                filtered_df, 
                x='temperature',
                nbins=20,
                title="Temperature Distribution"
            )
            st.plotly_chart(fig_hist_temp, use_container_width=True)
            
        with col2:
            st.subheader("💨 Wind Speed Distribution") 
            fig_hist_wind = px.histogram(
                filtered_df,
                x='wind_speed',
                nbins=20, 
                title="Wind Speed Distribution"
            )
            st.plotly_chart(fig_hist_wind, use_container_width=True)
        
        # Correlation plot
        st.subheader("🔗 Temperature vs Wind Speed")
        fig_scatter = px.scatter(
            filtered_df,
            x='temperature',
            y='wind_speed',
            color='city',
            title="Temperature vs Wind Speed Correlation"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    with tab3:
        st.subheader("🏙️ City-wise Weather Analysis")
        
        # City comparison
        city_stats = filtered_df.groupby('city').agg({
            'temperature': ['mean', 'min', 'max'],
            'wind_speed': 'mean',
            'id': 'count'
        }).round(2)
        
        city_stats.columns = ['Avg Temp', 'Min Temp', 'Max Temp', 'Avg Wind', 'Records']
        city_stats = city_stats.reset_index()
        
        # Bar charts
        col1, col2 = st.columns(2)
        
        with col1:
            fig_city_temp = px.bar(
                city_stats,
                x='city', 
                y='Avg Temp',
                title="Average Temperature by City"
            )
            st.plotly_chart(fig_city_temp, use_container_width=True)
            
        with col2:
            fig_city_wind = px.bar(
                city_stats,
                x='city',
                y='Avg Wind', 
                title="Average Wind Speed by City"
            )
            st.plotly_chart(fig_city_wind, use_container_width=True)
        
        # City statistics table
        st.subheader("📊 City Statistics")
        st.dataframe(city_stats, use_container_width=True)
    
    with tab4:
        st.subheader("📋 Weather Data Records")
        
        # Search functionality
        search_term = st.text_input("🔍 Search in weather descriptions:")
        if search_term:
            filtered_df = filtered_df[
                filtered_df['weather_descriptions'].str.contains(search_term, case=False, na=False)
            ]
        
        # Display data with formatting
        display_df = filtered_df.copy()
        if 'time' in display_df.columns:
            display_df['time'] = display_df['time'].dt.strftime('%Y-%m-%d %H:%M:%S')
        if 'inserted_at' in display_df.columns:
            display_df['inserted_at'] = display_df['inserted_at'].dt.strftime('%Y-%m-%d %H:%M:%S')
            
        st.dataframe(
            display_df,
            use_container_width=True,
            height=400
        )
        
        # Download button
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Data as CSV",
            data=csv,
            file_name=f'weather_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
            mime='text/csv'
        )

if __name__ == "__main__":
    main()