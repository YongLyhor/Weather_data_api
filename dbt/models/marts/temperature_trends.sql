{{ config(materialized='table') }}

/*
 * Temperature trends analysis
 * Shows temperature trends and patterns for analytics dashboard
 */

select
    city,
    weather_date,
    avg_temperature,
    
    -- Calculate moving averages
    avg(avg_temperature) over (
        partition by city 
        order by weather_date 
        rows between 2 preceding and current row
    ) as temp_3day_moving_avg,
    
    avg(avg_temperature) over (
        partition by city 
        order by weather_date 
        rows between 6 preceding and current row
    ) as temp_7day_moving_avg,
    
    -- Calculate temperature changes
    lag(avg_temperature) over (
        partition by city 
        order by weather_date
    ) as prev_day_temp,
    
    avg_temperature - lag(avg_temperature) over (
        partition by city 
        order by weather_date
    ) as temp_change,
    
    -- Temperature rankings
    rank() over (
        partition by city 
        order by avg_temperature desc
    ) as temp_rank_desc,
    
    -- Classification
    case 
        when avg_temperature - lag(avg_temperature) over (
            partition by city order by weather_date
        ) > 5 then 'Significant Increase'
        when avg_temperature - lag(avg_temperature) over (
            partition by city order by weather_date
        ) between 1 and 5 then 'Moderate Increase'
        when avg_temperature - lag(avg_temperature) over (
            partition by city order by weather_date
        ) between -1 and 1 then 'Stable'
        when avg_temperature - lag(avg_temperature) over (
            partition by city order by weather_date
        ) between -5 and -1 then 'Moderate Decrease'
        when avg_temperature - lag(avg_temperature) over (
            partition by city order by weather_date
        ) < -5 then 'Significant Decrease'
        else 'No Previous Data'
    end as temp_trend_category

from {{ ref('daily_weather_summary') }}
order by 
    city,
    weather_date desc