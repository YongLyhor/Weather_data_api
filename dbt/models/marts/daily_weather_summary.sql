{{ config(materialized='table') }}

/*
 * Daily weather summary mart
 * Aggregates weather data by day and city for dashboard consumption
 */

select
    city,
    weather_date,
    count(*) as observation_count,
    round(avg(temperature), 2) as avg_temperature,
    min(temperature) as min_temperature,
    max(temperature) as max_temperature,
    round(avg(wind_speed), 2) as avg_wind_speed,
    max(wind_speed) as max_wind_speed,
    
    -- Most common weather condition
    mode() within group (order by weather_descriptions) as most_common_weather,
    
    -- Temperature and wind categories
    mode() within group (order by temperature_category) as dominant_temp_category,
    mode() within group (order by wind_category) as dominant_wind_category,
    
    -- Data quality metrics
    min(inserted_at) as first_observation,
    max(inserted_at) as last_observation
    
from {{ ref('stg_weather_data') }}
group by 
    city,
    weather_date
order by 
    weather_date desc,
    city