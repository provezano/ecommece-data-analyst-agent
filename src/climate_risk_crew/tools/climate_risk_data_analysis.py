import json
import requests
import pandas as pd
import duckdb
import asyncio
import aiohttp
from typing import Type, Dict, List, Any, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from loguru import logger

DATA_SOURCES = {
    "climate_risk_by_country": {
        "url": "https://ds-tech-interview.proxy.beeceptor.com/get-climate-risk-by-country",
        "description": "Basic climate risk metrics by country with historical and current year WAPR data.",
        "columns": [
            "commodity", "country_code", "country_name", "year", 
            "hist_avg_wapr", "this_year_avg_wapr", "current_season", 
            "most_recent_season", "upcoming_season", "just_ended_season"
        ]
    },
    "climate_risk_compared_to_historical": {
        "url": "https://ds-tech-interview.proxy.beeceptor.com/get-climate-risk-compared-to-hist-avg-box",
        "description": "Risk level comparisons to 10-year historical averages.",
        "columns": [
            "commodity", "country_code", "country_name", "hist_risk_score",
            "this_year_risk_score", "upcoming_year_risk_score", "risk_level",
            "most_recent_season", "upcoming_season", "just_ended_season"
        ]
    },
    "climate_risk_current_vs_historical": {
        "url": "https://ds-tech-interview.proxy.beeceptor.com/get-climate-risk-current-vs-hist",
        "description": "Detailed trend analysis with statistical bounds and daily data.",
        "columns": [
            "commodity", "country_name", "hist_wapr", "this_year_wapr",
            "std_upper", "std_lower", "date_on", "season_status"
        ]
    },
    "climate_risk_global_avg_max": {
        "url": "https://ds-tech-interview.proxy.beeceptor.com/get-climate-risk-global-avg-max",
        "description": "Global averages and maximums by year and commodity.",
        "columns": [
            "commodity", "country_name", "country_code", "hist_max_wapr",
            "hist_avg_wapr", "year", "current_season", "past_season", "upcoming_season"
        ]
    },
    "climate_risk_most_similar_year": {
        "url": "https://ds-tech-interview.proxy.beeceptor.com/get-climate-risk-most-similar-year",
        "description": "Historical year similarity analysis with production and yield data.",
        "columns": [
            "commodity", "most_similar_growing_season_year", "hist_avg_wapr_of_most_similar_year",
            "risk_category", "star_rating", "total_production", "total_area_harvested",
            "country_name", "country_code", "current_season", "upcoming_season",
            "just_ended_season", "this_growing_season_year", "total_yield", "yield_rating"
        ]
    }
}


TABLE_SCHEMAS = {
    "climate_risk_by_country": [
        {"column": "commodity", "type": "Categorical", "dtype": "category", "description": "Name of the commodity or crop", "unique_values": "8 unique values: Wheat, Corn, etc."},
        {"column": "country_code", "type": "Categorical", "dtype": "category", "description": "ISO country code", "unique_values": "35 unique values (e.g., RU, US)"},
        {"column": "country_name", "type": "Categorical", "dtype": "category", "description": "Name of the country", "unique_values": "35 unique values (e.g., Russia, United States)"},
        {"column": "year", "type": "Numerical", "dtype": "Int64", "description": "Year of the data record", "unique_values": "13 unique values (2015-2027)"},
        {"column": "hist_avg_wapr", "type": "Numerical", "dtype": "float64", "description": "Historical average WAPR for the given year", "statistics": "Min: 8.3, Max: 53.1, Mean: 28.97"},
        {"column": "this_year_avg_wapr", "type": "Numerical", "dtype": "float64", "description": "WAPR for the current year", "statistics": "Min: 8.3, Max: 48.8, Mean: 30.35"},
        {"column": "current_season", "type": "Boolean", "dtype": "boolean", "description": "If the crop is currently in season", "unique_values": "True, False"},
        {"column": "most_recent_season", "type": "Boolean", "dtype": "boolean", "description": "If data is for the most recent season", "unique_values": "True, False"},
        {"column": "upcoming_season", "type": "Boolean", "dtype": "boolean", "description": "If data is for the upcoming season", "unique_values": "True, False"},
        {"column": "just_ended_season", "type": "Boolean", "dtype": "boolean", "description": "If data is for a season that just ended", "unique_values": "True, False"},
    ],
    "climate_risk_compared_to_historical": [
        {"column": "commodity", "type": "Categorical", "dtype": "category", "description": "Name of the commodity or crop", "unique_values": "8 unique values"},
        {"column": "country_name", "type": "Categorical", "dtype": "category", "description": "Name of the country", "unique_values": "35 unique values"},
        {"column": "country_code", "type": "Categorical", "dtype": "category", "description": "ISO country code", "unique_values": "35 unique values"},
        {"column": "hist_risk_score", "type": "Numerical", "dtype": "float64", "description": "Historical average risk score (10yr)", "statistics": "Min: 15.4, Max: 47.3, Mean: 29.90"},
        {"column": "this_year_risk_score", "type": "Numerical", "dtype": "float64", "description": "Climate risk score for current/ended season", "statistics": "Min: 14.2, Max: 48.6, Mean: 32.08"},
        {"column": "avg_risk_score_diff", "type": "Numerical", "dtype": "float64", "description": "Difference between historical and current risk", "unique_values": "64 unique values"},
        {"column": "upcoming_year_risk_score", "type": "Numerical", "dtype": "float64", "description": "Climate risk score for the upcoming year", "statistics": "Min: 8.3, Max: 48.8, Mean: 29.53"},
        {"column": "risk_level", "type": "Categorical", "dtype": "category", "description": "Climate risk level comparison", "unique_values": "4 values: Just as risky, Less risky, etc."},
        {"column": "current_season", "type": "Boolean", "dtype": "boolean", "description": "Flag for the current season", "unique_values": "True, False"},
        {"column": "just_ended_season", "type": "Boolean", "dtype": "boolean", "description": "Flag for a season that just ended", "unique_values": "True, False"},
        {"column": "upcoming_season", "type": "Boolean", "dtype": "boolean", "description": "Flag for an upcoming season", "unique_values": "True, False"},
    ],
    "climate_risk_current_vs_historical": [
        {"column": "commodity", "type": "Categorical", "dtype": "category", "description": "Name of the commodity or crop", "unique_values": "1 value: Cocoa beans"},
        {"column": "country_name", "type": "Categorical", "dtype": "category", "description": "Name of the country", "unique_values": "2 values: Brazil, Cote dIvoire"},
        {"column": "hist_wapr", "type": "Numerical", "dtype": "float64", "description": "Historical average risk score (10yr)", "statistics": "Min: 4.5, Max: 42.1, Mean: 17.08"},
        {"column": "this_year_wapr", "type": "Numerical", "dtype": "float64", "description": "WAPR for the current year", "statistics": "Min: 0.0, Max: 74.2, Mean: 13.72"},
        {"column": "std_upper", "type": "Numerical", "dtype": "float64", "description": "Upper bound of Historical risk score", "statistics": "Min: 6.5, Max: 65.4, Mean: 28.46"},
        {"column": "std_lower", "type": "Numerical", "dtype": "float64", "description": "Lower bound of historical risk score", "statistics": "Min: 0.0, Max: 24.2, Mean: 6.49"},
        {"column": "date_on", "type": "Date", "dtype": "datetime64[ns]", "description": "Date (YYYY-MM-DD)", "unique_values": "365 unique values"},
        {"column": "season_status", "type": "Categorical", "dtype": "category", "description": "The season status of the day", "unique_values": "1 value: in-season"},
    ],
    "climate_risk_global_avg_max": [
        {"column": "commodity", "type": "Categorical", "dtype": "category", "description": "Name of the commodity or crop", "unique_values": "6 unique values"},
        {"column": "country_name", "type": "Categorical", "dtype": "category", "description": "Name of the country ('Global' for world average)", "unique_values": "34 unique values"},
        {"column": "country_code", "type": "Categorical", "dtype": "category", "description": "ISO country code ('GLB' for Global)", "unique_values": "34 unique values"},
        {"column": "hist_max_wapr", "type": "Numerical", "dtype": "float64", "description": "The max risk score for the given year", "statistics": "Min: 20.7, Max: 100.0, Mean: 60.13"},
        {"column": "hist_avg_wapr", "type": "Numerical", "dtype": "float64", "description": "The average risk score for the given year", "statistics": "Min: 10.3, Max: 53.1, Mean: 29.30"},
        {"column": "year", "type": "Numerical", "dtype": "Int64", "description": "Year of the data record", "unique_values": "11 unique values (2016-2026)"},
        {"column": "current_season", "type": "Boolean", "dtype": "boolean", "description": "True if the given year is current season", "unique_values": "True, False"},
        {"column": "past_season", "type": "Boolean", "dtype": "boolean", "description": "True if the given year is a past season", "unique_values": "True, False"},
        {"column": "upcoming_season", "type": "Boolean", "dtype": "boolean", "description": "True if the given year is an upcoming season", "unique_values": "True, False"},
    ],
    "climate_risk_most_similar_year": [
        {"column": "commodity", "type": "Categorical", "dtype": "category", "description": "Name of the commodity or crop", "unique_values": "8 unique values"},
        {"column": "most_similar_growing_season_year", "type": "Numerical", "dtype": "Int64", "description": "The year most similar to the current season", "unique_values": "11 unique values"},
        {"column": "hist_avg_wapr_of_most_similar_year", "type": "Numerical", "dtype": "float64", "description": "Climate risk metric for the most similar year", "statistics": "Min: 16.8, Max: 51.6, Mean: 30.30"},
        {"column": "risk_category", "type": "Categorical", "dtype": "category", "description": "The climate category", "unique_values": "5 values: Low, Moderate, High, etc."},
        {"column": "star_rating", "type": "Numerical", "dtype": "Int64", "description": "Rating of the given year (1-5)", "unique_values": "4, 3, 5, 2"},
        {"column": "total_production", "type": "Numerical", "dtype": "float64", "description": "The total production", "statistics": "Min: 16500.0, Max: 1217673000.0, Mean: 71679153.97"},
        {"column": "total_area_harvested", "type": "Numerical", "dtype": "float64", "description": "The total area harvested", "statistics": "Min: 29558.0, Max: 219580000.0, Mean: 17914178.74"},
        {"column": "country_name", "type": "Categorical", "dtype": "category", "description": "Name of the country", "unique_values": "36 unique values"},
        {"column": "country_code", "type": "Categorical", "dtype": "category", "description": "ISO country code", "unique_values": "36 unique values"},
        {"column": "this_growing_season_year", "type": "Numerical", "dtype": "Int64", "description": "The current year of the growing season", "unique_values": "2 values: 2025, 2026"},
        {"column": "total_yield", "type": "Numerical", "dtype": "float64", "description": "The total yield of the given year", "statistics": "Min: 0.27, Max: 11.83, Mean: 3.47"},
        {"column": "yield_rating", "type": "Categorical", "dtype": "category", "description": "The yield rating in the given year", "unique_values": "4 values: Good, Neutral, Great, Fair"},
        {"column": "current_season", "type": "Boolean", "dtype": "boolean", "description": "Flag for current season", "unique_values": "True, False"},
        {"column": "upcoming_season", "type": "Boolean", "dtype": "boolean", "description": "Flag for upcoming season", "unique_values": "True, False"},
        {"column": "just_ended_season", "type": "Boolean", "dtype": "boolean", "description": "Flag for a season that just ended", "unique_values": "True, False"},
    ]
}


class TableSchemaInput(BaseModel):
    """Input schema for GetTableSchemaTool."""
    table_name: str = Field(..., description="The name of the table to retrieve the schema for")

class FetchAndQueryInput(BaseModel):
    """Input schema for FetchAndQueryDatasetTool."""
    table_name: str = Field(..., description="The name of the table/dataset to fetch")
    query: str = Field(..., description="SQL query to execute on the dataset")

class ApplyDtypesInput(BaseModel):
    """Input schema for ApplyDtypesTool."""
    table_name: str = Field(..., description="The name of the table to apply data types for")

def apply_dtypes(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """Apply correct data types to DataFrame columns based on TABLE_SCHEMAS."""

    if df is None:
        raise ValueError(f"DataFrameNoneError: DataFrame is None for table '{table_name}'")
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"DataFrameTypeError: Expected pandas DataFrame for table '{table_name}', got {type(df).__name__}")
    if df.empty:
        raise ValueError(f"DataFrameEmptyError: DataFrame is empty for table '{table_name}'")
    

    schema = TABLE_SCHEMAS.get(table_name)
    if not schema:
        error_msg = f"SchemaNotFoundWarning: No schema found for table '{table_name}'. Available schemas: {list(TABLE_SCHEMAS.keys())}"
        logger.warning(error_msg)
        return df
    
    if not isinstance(schema, list):
        raise TypeError(f"SchemaTypeError: Schema for table '{table_name}' should be a list, got {type(schema).__name__}")

    conversion_errors = []
    successful_conversions = 0
    
    for i, column_info in enumerate(schema):
        try:

            if not isinstance(column_info, dict):
                raise TypeError(f"ColumnInfoTypeError: Column info at index {i} should be a dict, got {type(column_info).__name__}")
            
            column = column_info.get("column")
            dtype = column_info.get("dtype")
            
            if not column:
                raise ValueError(f"ColumnNameMissingError: Column name missing at schema index {i}")
            if not dtype:
                raise ValueError(f"DtypeMissingError: Dtype missing for column '{column}' at schema index {i}")


            if column not in df.columns:
                logger.warning(f"ColumnNotFoundWarning: Column '{column}' from schema not found in DataFrame. Available columns: {list(df.columns)}")
                continue


            original_dtype = str(df[column].dtype)
            
            try:

                if dtype == 'boolean':
                    if df[column].dtype == 'object':
                        bool_map = {'true': True, 'false': False}
                        df[column] = df[column].astype(str).str.lower().map(bool_map)
                    df[column] = df[column].astype(dtype)
                

                elif dtype in ['float64', 'Int64']:
                    df[column] = pd.to_numeric(df[column], errors='coerce')
                    df[column] = df[column].astype(dtype)
                

                else:
                    df[column] = df[column].astype(dtype)
                
                successful_conversions += 1
                logger.success(f"Converted column '{column}': {original_dtype} -> {dtype}")

            except Exception as conversion_error:
                error_details = {
                    'column': column,
                    'target_dtype': dtype,
                    'original_dtype': original_dtype,
                    'error': str(conversion_error),
                    'sample_values': df[column].head(3).tolist() if len(df) > 0 else []
                }
                conversion_errors.append(error_details)
                logger.warning(f"ConversionWarning: Could not convert column '{column}' from {original_dtype} to '{dtype}'. Error: {conversion_error}")

        except Exception as e:
            error_details = {
                'column': column_info.get("column", f"unknown_at_index_{i}"),
                'schema_index': i,
                'error': str(e),
                'column_info': column_info
            }
            conversion_errors.append(error_details)
            logger.warning(f"SchemaProcessingWarning: Error processing schema at index {i}: {e}")
    

    logger.info(f"Data type conversion summary for '{table_name}': {successful_conversions} successful, {len(conversion_errors)} warnings")
    
    if conversion_errors and len(conversion_errors) == len(schema):
        raise ValueError(f"DataTypeConversionError: All data type conversions failed for table '{table_name}'. Errors: {conversion_errors[:3]}")
    
    return df


class ListAvailableTablesTool(BaseTool):
    name: str = "list_available_tables"
    description: str = "Lists all available climate risk datasets with their descriptions and columns. Use this to discover what data sources are available for analysis."
    
    def _run(self) -> str:
        """Returns a JSON string of all available tables with their metadata."""
        try:
            if not DATA_SOURCES:
                return "DataSourceError: DATA_SOURCES dictionary is empty or None"
            if not isinstance(DATA_SOURCES, dict):
                return f"DataSourceError: DATA_SOURCES should be a dictionary, got {type(DATA_SOURCES).__name__}"
            logger.info(f"Found {len(DATA_SOURCES)} data sources")
        except Exception as e:
            return f"DataSourceValidationError: Error validating DATA_SOURCES: {str(e)}"
        
        try:
            for table_name, table_info in DATA_SOURCES.items():
                if not isinstance(table_info, dict):
                    return f"DataSourceStructureError: Table '{table_name}' info should be a dictionary, got {type(table_info).__name__}"
                
                required_fields = ['url', 'description', 'columns']
                for field in required_fields:
                    if field not in table_info:
                        return f"DataSourceFieldError: Table '{table_name}' missing required field '{field}'"
                    if not table_info[field]:
                        return f"DataSourceFieldError: Table '{table_name}' has empty or None value for field '{field}'"
                
                # Validate URL format
                url = table_info['url']
                if not isinstance(url, str) or not url.startswith(('http://', 'https://')):
                    return f"DataSourceURLError: Table '{table_name}' has invalid URL format: {url}"
                
                # Validate columns is a list
                columns = table_info['columns']
                if not isinstance(columns, list) or len(columns) == 0:
                    return f"DataSourceColumnsError: Table '{table_name}' columns should be a non-empty list, got {type(columns).__name__} with {len(columns) if isinstance(columns, list) else 'N/A'} items"
                    
            logger.info(f"Validated all {len(DATA_SOURCES)} data source structures")
        except Exception as e:
            return f"DataSourceStructureValidationError: Error validating data source structures: {str(e)}"
        
        try:
            json_result = json.dumps(DATA_SOURCES, indent=2)
            if not json_result:
                return "SerializationError: Failed to serialize DATA_SOURCES - result is empty"
            logger.info(f"Successfully serialized data sources: {len(json_result)} characters")
            return json_result
        except json.JSONEncodeError as e:
            return f"JSONSerializationError: Failed to serialize DATA_SOURCES to JSON. Content sample: {str(list(DATA_SOURCES.keys()))}. Details: {str(e)}"
        except Exception as e:
            return f"DataSourceSerializationError: Unexpected error serializing DATA_SOURCES: {str(e)}"

class GetTableSchemaTool(BaseTool):
    name: str = "get_table_schema"
    description: str = "Retrieves the detailed schema for a specific climate risk dataset table, including column types, descriptions, and statistics."
    args_schema: Type[BaseModel] = TableSchemaInput
    
    def _run(self, table_name: str) -> str:
        """Returns the detailed schema for the specified table."""
        try:
            if not table_name:
                raise ValueError("TableNameError: Table name cannot be empty or None")
            if not isinstance(table_name, str):
                raise TypeError(f"TableNameError: Table name must be a string, got {type(table_name).__name__}")
            table_name = table_name.strip()
            if not table_name:
                raise ValueError("TableNameError: Table name cannot be empty after stripping whitespace")
        except (ValueError, TypeError) as e:
            return str(e)
        except Exception as e:
            return f"InputValidationError: Unexpected error validating table name input: {str(e)}"
        
        try:
            if table_name not in TABLE_SCHEMAS:
                available_tables = list(TABLE_SCHEMAS.keys())
                error_msg = f"SchemaNotFoundError: Table '{table_name}' not found in schema definitions. Available tables: {available_tables}"
                return error_msg
        except Exception as e:
            return f"SchemaLookupError: Error checking if table '{table_name}' exists in schema: {str(e)}"
        
        try:
            schema = TABLE_SCHEMAS[table_name]
            if not schema:
                return f"EmptySchemaError: Schema for table '{table_name}' is empty or None"
            if not isinstance(schema, list):
                return f"SchemaFormatError: Schema for table '{table_name}' should be a list, got {type(schema).__name__}"
            logger.info(f"Retrieved schema for {table_name}: {len(schema)} columns")
        except KeyError as e:
            return f"SchemaKeyError: Table '{table_name}' key not found in TABLE_SCHEMAS: {str(e)}"
        except Exception as e:
            return f"SchemaRetrievalError: Unexpected error retrieving schema for table '{table_name}': {str(e)}"
        
        try:
            json_result = json.dumps(schema, indent=2)
            if not json_result:
                return f"SerializationError: Failed to serialize schema for table '{table_name}' - result is empty"
            return json_result
        except json.JSONEncodeError as e:
            return f"JSONSerializationError: Failed to serialize schema for table '{table_name}' to JSON. Schema content: {str(schema)[:200]}... Details: {str(e)}"
        except Exception as e:
            return f"SchemaSerializationError: Unexpected error serializing schema for table '{table_name}': {str(e)}"

class FetchAndQueryDatasetTool(BaseTool):
    name: str = "fetch_and_query_dataset"
    description: str = "Fetches climate risk data from an API endpoint and executes SQL queries on it using DuckDB. Returns the query results as a JSON string."
    args_schema: Type[BaseModel] = FetchAndQueryInput
    
    def _run(self, table_name: str, query: str) -> str:
        """Fetch data from an endpoint and analyze it with SQL query."""

        try:
            if table_name not in DATA_SOURCES:
                available_tables = list(DATA_SOURCES.keys())
                error_msg = f"TableNotFoundError: Table '{table_name}' not found. Available tables: {available_tables}"
                return error_msg
        except Exception as e:
            return f"TableValidationError: Unexpected error validating table name '{table_name}': {str(e)}"

        try:
            logger.info(f"Fetching data from: {table_name}")
            url = DATA_SOURCES[table_name]["url"]
            logger.debug(f"API URL: {url}")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
        except requests.exceptions.Timeout:
            error_msg = f"APITimeoutError: Request to {table_name} API timed out after 30 seconds. URL: {url}"
            logger.error(error_msg)
            return error_msg
        except requests.exceptions.ConnectionError as e:
            error_msg = f"APIConnectionError: Failed to connect to {table_name} API. URL: {url}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except requests.exceptions.HTTPError as e:
            error_msg = f"APIHTTPError: HTTP error {response.status_code} for {table_name}. URL: {url}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"APIRequestError: Unexpected error fetching data from {table_name}. URL: {url}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg

        try:
            response_data = response.json()
            if not isinstance(response_data, list):
                raise ValueError(f"Expected JSON array, got {type(response_data).__name__}")
            if len(response_data) == 0:
                raise ValueError("API returned empty dataset")
            logger.success(f"Parsed JSON response: {len(response_data)} records")
        except json.JSONDecodeError as e:
            error_msg = f"JSONParseError: Failed to parse JSON response from {table_name}. Response content: {response.text[:200]}... Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except ValueError as e:
            error_msg = f"DataValidationError: Invalid data structure from {table_name} API. {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"ResponseProcessingError: Unexpected error processing response from {table_name}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            dataset_df = pd.DataFrame(response_data)
            if dataset_df.empty:
                raise ValueError("DataFrame creation resulted in empty dataset")
            logger.success(f"Created DataFrame: {dataset_df.shape}")
        except Exception as e:
            error_msg = f"DataFrameCreationError: Failed to create DataFrame from {table_name} data. Data sample: {str(response_data[:2]) if len(response_data) > 0 else 'No data'}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            original_dtypes = dataset_df.dtypes.to_dict()
            dataset_df = apply_dtypes(dataset_df, table_name)
            logger.success(f"Applied data types for {table_name}")
        except Exception as e:
            error_msg = f"DataTypeConversionError: Failed to apply data types for {table_name}. Original dtypes: {original_dtypes}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            if not query.strip():
                raise ValueError("SQL query is empty or contains only whitespace")
            
            with duckdb.connect() as conn:
                rel = conn.from_df(dataset_df).set_alias(table_name)
                results_df = rel.query(virtual_table_name=table_name, sql_query=query).df()
                
            if results_df is None:
                raise ValueError("SQL query returned None")
            logger.success(f"Executed SQL query: {len(results_df)} result records")
        except duckdb.Error as e:
            error_msg = f"SQLExecutionError: DuckDB error executing query on {table_name}. Query: {query[:100]}{'...' if len(query) > 100 else ''}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"QueryProcessingError: Unexpected error executing SQL query on {table_name}. Query: {query[:100]}{'...' if len(query) > 100 else ''}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            json_result = results_df.to_json(orient='records', indent=2)
            if not json_result or json_result == "[]":
                logger.warning(f"Query executed successfully but returned no results")
            else:
                logger.success(f"Successfully processed {table_name}: {len(results_df)} records returned")
            return json_result
        except Exception as e:
            error_msg = f"JSONSerializationError: Failed to serialize results to JSON for {table_name}. DataFrame shape: {results_df.shape}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg

def cache_function_for_fetch_tool(args, result):
    """Custom caching logic for FetchAndQueryDatasetTool."""
    if isinstance(result, str) and ("Error" in result or "not found" in result):
        return False
    return True
    
class AsyncFetchAndQueryDatasetTool(BaseTool):
    name: str = "async_fetch_and_query_dataset"
    description: str = "Asynchronously fetches climate risk data from an API endpoint and executes SQL queries on it using DuckDB. Non-blocking version for better performance."
    args_schema: Type[BaseModel] = FetchAndQueryInput
    
    async def _run(self, table_name: str, query: str) -> str:
        """Asynchronously fetch data from an endpoint and analyze it with SQL query."""

        try:
            if table_name not in DATA_SOURCES:
                available_tables = list(DATA_SOURCES.keys())
                error_msg = f"AsyncTableNotFoundError: Table '{table_name}' not found. Available tables: {available_tables}"
                return error_msg
        except Exception as e:
            return f"AsyncTableValidationError: Unexpected error validating table name '{table_name}': {str(e)}"
        
        # asynchronously
        try:
            logger.info(f"Asynchronously fetching data from: {table_name}")
            url = DATA_SOURCES[table_name]["url"]
            logger.debug(f"Async API URL: {url}")
            
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url) as response:
                    if response.status != 200:
                        raise aiohttp.ClientResponseError(
                            request_info=response.request_info,
                            history=response.history,
                            status=response.status,
                            message=f"HTTP {response.status}"
                        )
                    response_data = await response.json()
        except asyncio.TimeoutError:
            error_msg = f"AsyncAPITimeoutError: Async request to {table_name} API timed out after 30 seconds. URL: {url}"
            logger.error(error_msg)
            return error_msg
        except aiohttp.ClientConnectionError as e:
            error_msg = f"AsyncAPIConnectionError: Failed to connect to {table_name} API asynchronously. URL: {url}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except aiohttp.ClientResponseError as e:
            error_msg = f"AsyncAPIHTTPError: HTTP error {e.status} for {table_name}. URL: {url}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except aiohttp.ClientError as e:
            error_msg = f"AsyncAPIClientError: aiohttp client error fetching {table_name}. URL: {url}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"AsyncAPIRequestError: Unexpected error in async request to {table_name}. URL: {url}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            if not isinstance(response_data, list):
                raise ValueError(f"Expected JSON array, got {type(response_data).__name__}")
            if len(response_data) == 0:
                raise ValueError("API returned empty dataset")
            logger.success(f"Parsed async JSON response: {len(response_data)} records")
        except ValueError as e:
            error_msg = f"AsyncDataValidationError: Invalid data structure from {table_name} API. {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"AsyncResponseProcessingError: Unexpected error processing async response from {table_name}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            dataset_df = pd.DataFrame(response_data)
            if dataset_df.empty:
                raise ValueError("DataFrame creation resulted in empty dataset")
            logger.success(f"Created async DataFrame: {dataset_df.shape}")
        except Exception as e:
            error_msg = f"AsyncDataFrameCreationError: Failed to create DataFrame from {table_name} async data. Data sample: {str(response_data[:2]) if len(response_data) > 0 else 'No data'}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            original_dtypes = dataset_df.dtypes.to_dict()
            dataset_df = apply_dtypes(dataset_df, table_name)
            logger.success(f"Applied data types for async {table_name}")
        except Exception as e:
            error_msg = f"AsyncDataTypeConversionError: Failed to apply data types for {table_name}. Original dtypes: {original_dtypes}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            if not query.strip():
                raise ValueError("SQL query is empty or contains only whitespace")
            
            with duckdb.connect() as conn:
                rel = conn.from_df(dataset_df).set_alias(table_name)
                results_df = rel.query(virtual_table_name=table_name, sql_query=query).df()
                
            if results_df is None:
                raise ValueError("SQL query returned None")
            logger.success(f"Executed async SQL query: {len(results_df)} result records")
        except duckdb.Error as e:
            error_msg = f"AsyncSQLExecutionError: DuckDB error executing query on {table_name}. Query: {query[:100]}{'...' if len(query) > 100 else ''}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"AsyncQueryProcessingError: Unexpected error executing SQL query on {table_name}. Query: {query[:100]}{'...' if len(query) > 100 else ''}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg


        try:
            json_result = results_df.to_json(orient='records', indent=2)
            if not json_result or json_result == "[]":
                logger.warning(f"Async query executed successfully but returned no results")
            else:
                logger.success(f"Successfully processed async {table_name}: {len(results_df)} records returned")
            return json_result
        except Exception as e:
            error_msg = f"AsyncJSONSerializationError: Failed to serialize async results to JSON for {table_name}. DataFrame shape: {results_df.shape}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg