{{ config(materialized='view') }}

/* 
 * Staging model for raw weather data
 * This model cleans and standardizes the raw weather data
 */

select
    id,
    city,
    temperature,
    weather_descriptions,
    wind_speed,
    time as weather_time,
    inserted_at,
    utc_offset,
    -- Add calculated fields
    case 
        when temperature < 0 then 'Freezing'
        when temperature between 0 and 15 then 'Cold'
        when temperature between 16 and 25 then 'Moderate'
        when temperature > 25 then 'Hot'
        else 'Unknown'
    end as temperature_category,
    
    case 
        when wind_speed < 10 then 'Light'
        when wind_speed between 10 and 25 then 'Moderate'
        when wind_speed > 25 then 'Strong'
        else 'Unknown'
    end as wind_category,
    
    -- Extract date components
    date(time) as weather_date,
    extract(hour from time) as weather_hour
    
from {{ source('weather_data', 'weather') }}