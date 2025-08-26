"""
Data configuration for ecommerce analytics crew.

This file contains all the data source definitions and table schemas
used by the ecommerce data analysis tools.
"""

# Data source definitions with file paths, descriptions, and column lists
DATA_SOURCES = {
    "global_sales_performance_overview": {
        "file_path": "data/global_sales_performance_overview.json",
        "description": "Global sales performance metrics by product category and region with historical and current year data.",
        "columns": [
            "product_category", "customer_region", "region_code", "historical_peak_performance_score", 
            "historical_avg_performance_score", "year", "is_current_sales_period", 
            "is_past_sales_period", "is_upcoming_sales_period"
        ]
    },
    "customer_engagement_by_region": {
        "file_path": "data/customer_engagement_by_region.json",
        "description": "Customer engagement scores by region and product category with seasonal patterns.",
        "columns": [
            "product_category", "region_code", "customer_region", "year",
            "historical_avg_engagement_score", "current_year_avg_engagement_score", 
            "is_current_sales_period", "is_most_recent_sales_period", 
            "is_upcoming_sales_period", "is_just_ended_sales_period"
        ]
    },
    "daily_sales_performance_trends": {
        "file_path": "data/daily_sales_performance_trends.json",
        "description": "Daily sales performance trends with promotional data and statistical bounds.",
        "columns": [
            "product_category", "customer_region", "historical_daily_sales_k", "current_daily_sales_k",
            "upper_bound_sales", "lower_bound_sales", "date", "promo_day_status"
        ]
    },
    "sales_forecast_analog_analysis": {
        "file_path": "data/sales_forecast_analog_analysis.json",
        "description": "Sales forecasting and market analysis with competitiveness metrics and conversion data.",
        "columns": [
            "product_category", "most_similar_sales_year", "avg_sales_of_similar_year_m", 
            "market_competitiveness", "customer_satisfaction_score", "total_units_sold",
            "total_ad_spend_k", "customer_region", "region_code", "is_current_sales_period",
            "is_upcoming_sales_period", "is_just_ended_sales_period", "current_fiscal_year",
            "conversion_rate_pct", "total_yield_unit", "conversion_rating", 
            "total_production_unit", "total_area_harvested_unit"
        ]
    },
    "customer_churn_risk_comparison": {
        "file_path": "data/customer_churn_risk_comparison.json",
        "description": "Customer churn risk analysis by region and product category with risk level comparisons.",
        "columns": [
            "product_category", "customer_region", "region_code", "historical_churn_risk_score",
            "current_year_churn_risk_score", "avg_risk_score_diff", "upcoming_year_churn_risk_score", 
            "churn_risk_level", "current_season", "is_just_ended_sales_period", "is_upcoming_sales_period"
        ]
    }
}

# Detailed table schemas with column types, descriptions, and metadata
TABLE_SCHEMAS = {
    "global_sales_performance_overview": [
        {"column": "product_category", "type": "Categorical", "dtype": "category", "description": "Product category name", "unique_values": "Multiple categories: Electronics, Beauty, Luxury Goods, etc."},
        {"column": "customer_region", "type": "Categorical", "dtype": "category", "description": "Customer region name", "unique_values": "Multiple regions: North America, Europe, Asia, etc."},
        {"column": "region_code", "type": "Categorical", "dtype": "category", "description": "Region ISO code", "unique_values": "Region codes: US, EU, BR, etc."},
        {"column": "historical_peak_performance_score", "type": "Numerical", "dtype": "float64", "description": "Historical peak sales performance score", "statistics": "Performance metric for peak periods"},
        {"column": "historical_avg_performance_score", "type": "Numerical", "dtype": "float64", "description": "Historical average sales performance score", "statistics": "Average performance metric"},
        {"column": "year", "type": "Numerical", "dtype": "Int64", "description": "Year of the data record", "unique_values": "Years from 2016 onwards"},
        {"column": "is_current_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for current sales period", "unique_values": "true, false"},
        {"column": "is_past_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for past sales period", "unique_values": "true, false"},
        {"column": "is_upcoming_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for upcoming sales period", "unique_values": "true, false"},
    ],
    "customer_engagement_by_region": [
        {"column": "product_category", "type": "Categorical", "dtype": "category", "description": "Product category name", "unique_values": "Electronics, Beauty, Home Goods, etc."},
        {"column": "region_code", "type": "Categorical", "dtype": "category", "description": "Region ISO code", "unique_values": "RU, CN, US, etc."},
        {"column": "customer_region", "type": "Categorical", "dtype": "category", "description": "Customer region name", "unique_values": "Eastern Europe, East Asia, etc."},
        {"column": "year", "type": "Numerical", "dtype": "Int64", "description": "Year of the data record", "unique_values": "2023, 2024, etc."},
        {"column": "historical_avg_engagement_score", "type": "Numerical", "dtype": "float64", "description": "Historical average customer engagement score", "statistics": "Engagement metrics"},
        {"column": "current_year_avg_engagement_score", "type": "Numerical", "dtype": "float64", "description": "Current year average engagement score", "statistics": "Current engagement metrics"},
        {"column": "is_current_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for current sales period", "unique_values": "true, false"},
        {"column": "is_most_recent_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for most recent sales period", "unique_values": "true, false"},
        {"column": "is_upcoming_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for upcoming sales period", "unique_values": "true, false"},
        {"column": "is_just_ended_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for just ended sales period", "unique_values": "true, false"},
    ],
    "daily_sales_performance_trends": [
        {"column": "product_category", "type": "Categorical", "dtype": "category", "description": "Product category name", "unique_values": "Luxury Goods, Electronics, etc."},
        {"column": "customer_region", "type": "Categorical", "dtype": "category", "description": "Customer region name", "unique_values": "South America, North America, etc."},
        {"column": "historical_daily_sales_k", "type": "Numerical", "dtype": "float64", "description": "Historical daily sales in thousands", "statistics": "Daily sales historical data"},
        {"column": "current_daily_sales_k", "type": "Numerical", "dtype": "float64", "description": "Current daily sales in thousands", "statistics": "Current daily sales data"},
        {"column": "upper_bound_sales", "type": "Numerical", "dtype": "float64", "description": "Upper bound of sales range", "statistics": "Statistical upper bound"},
        {"column": "lower_bound_sales", "type": "Numerical", "dtype": "float64", "description": "Lower bound of sales range", "statistics": "Statistical lower bound"},
        {"column": "date", "type": "Date", "dtype": "datetime64[ns]", "description": "Date (YYYY-MM-DD)", "unique_values": "Daily dates"},
        {"column": "promo_day_status", "type": "Categorical", "dtype": "category", "description": "Promotional day status", "unique_values": "Promotion Active, No Promotion"},
    ],
    "sales_forecast_analog_analysis": [
        {"column": "product_category", "type": "Categorical", "dtype": "category", "description": "Product category name", "unique_values": "Health & Wellness, Beauty, etc."},
        {"column": "most_similar_sales_year", "type": "Numerical", "dtype": "Int64", "description": "Year most similar to current sales pattern", "unique_values": "Historical years"},
        {"column": "avg_sales_of_similar_year_m", "type": "Numerical", "dtype": "float64", "description": "Average sales of similar year in millions", "statistics": "Sales metrics in millions"},
        {"column": "market_competitiveness", "type": "Categorical", "dtype": "category", "description": "Market competitiveness level", "unique_values": "Low, Medium, High"},
        {"column": "customer_satisfaction_score", "type": "Numerical", "dtype": "Int64", "description": "Customer satisfaction score (1-5)", "unique_values": "1, 2, 3, 4, 5"},
        {"column": "total_units_sold", "type": "Numerical", "dtype": "float64", "description": "Total units sold", "statistics": "Unit sales data"},
        {"column": "total_ad_spend_k", "type": "Numerical", "dtype": "float64", "description": "Total advertising spend in thousands", "statistics": "Ad spend metrics"},
        {"column": "customer_region", "type": "Categorical", "dtype": "category", "description": "Customer region", "unique_values": "Global, Regional"},
        {"column": "region_code", "type": "Categorical", "dtype": "category", "description": "Region code", "unique_values": "GLB, etc."},
        {"column": "conversion_rate_pct", "type": "Numerical", "dtype": "float64", "description": "Conversion rate percentage", "statistics": "Conversion metrics"},
        {"column": "conversion_rating", "type": "Categorical", "dtype": "category", "description": "Conversion rating", "unique_values": "Good, Average, Excellent"},
    ],
    "customer_churn_risk_comparison": [
        {"column": "product_category", "type": "Categorical", "dtype": "category", "description": "Product category name", "unique_values": "Home Goods, Groceries, etc."},
        {"column": "customer_region", "type": "Categorical", "dtype": "category", "description": "Customer region name", "unique_values": "Southeast Asia, East Asia, etc."},
        {"column": "region_code", "type": "Categorical", "dtype": "category", "description": "Region ISO code", "unique_values": "ID, CN, BR, etc."},
        {"column": "historical_churn_risk_score", "type": "Numerical", "dtype": "float64", "description": "Historical churn risk score", "statistics": "Historical churn metrics"},
        {"column": "current_year_churn_risk_score", "type": "Numerical", "dtype": "float64", "description": "Current year churn risk score", "statistics": "Current churn metrics"},
        {"column": "avg_risk_score_diff", "type": "Numerical", "dtype": "float64", "description": "Average risk score difference", "statistics": "Risk score change"},
        {"column": "upcoming_year_churn_risk_score", "type": "Numerical", "dtype": "float64", "description": "Upcoming year churn risk score", "statistics": "Predicted churn metrics"},
        {"column": "churn_risk_level", "type": "Categorical", "dtype": "category", "description": "Churn risk level", "unique_values": "Stable, Low, Medium, High"},
        {"column": "current_season", "type": "Boolean", "dtype": "boolean", "description": "If data is for current season", "unique_values": "true, false"},
        {"column": "is_just_ended_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If sales period just ended", "unique_values": "true, false"},
        {"column": "is_upcoming_sales_period", "type": "Boolean", "dtype": "boolean", "description": "If data is for upcoming sales period", "unique_values": "true, false"},
    ]
}
