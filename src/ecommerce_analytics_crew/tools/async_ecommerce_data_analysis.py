"""
Async versions of ecommerce data analysis tools for improved performance.

These async tools are designed to handle I/O-bound operations more efficiently
by allowing other operations to continue while waiting for file reads, data processing,
and other potentially blocking operations.
"""

import json
import os
import pandas as pd
import duckdb
import asyncio
import aiofiles
from typing import Type, Dict, List, Any, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from concurrent.futures import ThreadPoolExecutor

from src.config.data_config import DATA_SOURCES, TABLE_SCHEMAS
from src.config.logging_config import get_logger

logger = get_logger(__name__)


def async_cache_function_for_fetch_tool(args, result):
    """Custom caching logic for AsyncFetchAndQueryDatasetTool."""
    if isinstance(result, str) and ("Error" in result or "not found" in result):
        return False
    
    try:
        table_name = args.get('table_name', '')
        query = args.get('query', '')
        
        if len(result) > 100000:
            return False
            
        if 'SELECT' in query.upper() and 'GROUP BY' not in query.upper():
            return True
            
        if 'COUNT' in query.upper():
            return True
            
        if 'LIMIT' in query.upper():
            try:
                limit_part = query.upper().split('LIMIT')[1].strip().split()[0]
                limit_value = int(limit_part)
                if limit_value > 1000:
                    return False
            except:
                pass
        
        return True
    except Exception:
        return True


class AsyncTableSchemaInput(BaseModel):
    """Input schema for AsyncGetTableSchemaTool."""
    table_name: str = Field(..., description="The name of the table to retrieve the schema for")


class AsyncFetchAndQueryInput(BaseModel):
    """Input schema for AsyncFetchAndQueryDatasetTool."""
    table_name: str = Field(..., description="The name of the table/dataset to fetch")
    query: str = Field(..., description="SQL query to execute on the dataset")


async def apply_dtypes_async(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """Async version of apply_dtypes function."""
    def _apply_dtypes_sync():
        """Synchronous dtype application to run in thread pool."""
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

    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor() as executor:
        result_df = await loop.run_in_executor(executor, _apply_dtypes_sync)
    
    return result_df


class AsyncListAvailableTablesTool(BaseTool):
    name: str = "async_list_available_tables"
    description: str = "Async version: Lists all available ecommerce datasets with their descriptions and columns. Use this to discover what data sources are available for analysis."
    cache_function = lambda args, result: not (isinstance(result, str) and ("Error" in result or "not found" in result))
    
    async def _arun(self) -> str:
        """Async version: Returns a JSON string of all available tables with their metadata."""
        def _validate_and_serialize():
            """Synchronous validation and serialization to run in thread pool."""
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
                    
                    required_fields = ['file_path', 'description', 'columns']
                    for field in required_fields:
                        if field not in table_info:
                            return f"DataSourceFieldError: Table '{table_name}' missing required field '{field}'"
                        if not table_info[field]:
                            return f"DataSourceFieldError: Table '{table_name}' has empty or None value for field '{field}'"
                    
                    # Validate file path
                    file_path = table_info['file_path']
                    if not isinstance(file_path, str):
                        return f"DataSourceFilePathError: Table '{table_name}' has invalid file path format: {file_path}"
                    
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

        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(executor, _validate_and_serialize)
        
        return result

    def _run(self) -> str:
        """Synchronous fallback method."""
        return asyncio.run(self._arun())


class AsyncGetTableSchemaTool(BaseTool):
    name: str = "async_get_table_schema"
    description: str = "Async version: Retrieves the detailed schema for a specific ecommerce dataset table, including column types, descriptions, and statistics."
    args_schema: Type[BaseModel] = AsyncTableSchemaInput
    cache_function = lambda args, result: not (isinstance(result, str) and ("Error" in result or "not found" in result))
    
    async def _arun(self, table_name: str) -> str:
        """Async version: Returns the detailed schema for the specified table."""
        def _validate_and_get_schema():
            """Synchronous schema retrieval to run in thread pool."""
            try:
                if not table_name:
                    raise ValueError("TableNameError: Table name cannot be empty or None")
                if not isinstance(table_name, str):
                    raise TypeError(f"TableNameError: Table name must be a string, got {type(table_name).__name__}")
                table_name_clean = table_name.strip()
                if not table_name_clean:
                    raise ValueError("TableNameError: Table name cannot be empty after stripping whitespace")
            except (ValueError, TypeError) as e:
                return str(e)
            except Exception as e:
                return f"InputValidationError: Unexpected error validating table name input: {str(e)}"
            
            try:
                if table_name_clean not in TABLE_SCHEMAS:
                    available_tables = list(TABLE_SCHEMAS.keys())
                    error_msg = f"SchemaNotFoundError: Table '{table_name_clean}' not found in schema definitions. Available tables: {available_tables}"
                    return error_msg
            except Exception as e:
                return f"SchemaLookupError: Error checking if table '{table_name_clean}' exists in schema: {str(e)}"
            
            try:
                schema = TABLE_SCHEMAS[table_name_clean]
                if not schema:
                    return f"EmptySchemaError: Schema for table '{table_name_clean}' is empty or None"
                if not isinstance(schema, list):
                    return f"SchemaFormatError: Schema for table '{table_name_clean}' should be a list, got {type(schema).__name__}"
                logger.info(f"Retrieved schema for {table_name_clean}: {len(schema)} columns")
            except KeyError as e:
                return f"SchemaKeyError: Table '{table_name_clean}' key not found in TABLE_SCHEMAS: {str(e)}"
            except Exception as e:
                return f"SchemaRetrievalError: Unexpected error retrieving schema for table '{table_name_clean}': {str(e)}"
            
            try:
                json_result = json.dumps(schema, indent=2)
                if not json_result:
                    return f"SerializationError: Failed to serialize schema for table '{table_name_clean}' - result is empty"
                return json_result
            except json.JSONEncodeError as e:
                return f"JSONSerializationError: Failed to serialize schema for table '{table_name_clean}' to JSON. Schema content: {str(schema)[:200]}... Details: {str(e)}"
            except Exception as e:
                return f"SchemaSerializationError: Unexpected error serializing schema for table '{table_name_clean}': {str(e)}"

        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(executor, _validate_and_get_schema)
        
        return result

    def _run(self, table_name: str) -> str:
        """Synchronous fallback method."""
        return asyncio.run(self._arun(table_name))


class AsyncFetchAndQueryDatasetTool(BaseTool):
    name: str = "async_fetch_and_query_dataset"
    description: str = "Async version: Loads ecommerce data from JSON files and executes SQL queries on it using DuckDB. Returns the query results as a JSON string. Optimized for large datasets and I/O operations."
    args_schema: Type[BaseModel] = AsyncFetchAndQueryInput
    cache_function = async_cache_function_for_fetch_tool
    
    async def _arun(self, table_name: str, query: str) -> str:
        """Async version: Load data from a JSON file and analyze it with SQL query."""
        try:
            if table_name not in DATA_SOURCES:
                available_tables = list(DATA_SOURCES.keys())
                error_msg = f"TableNotFoundError: Table '{table_name}' not found. Available tables: {available_tables}"
                return error_msg
        except Exception as e:
            return f"TableValidationError: Unexpected error validating table name '{table_name}': {str(e)}"

        try:
            logger.info(f"Loading data from: {table_name}")
            file_path = DATA_SOURCES[table_name]["file_path"]
            logger.debug(f"File path: {file_path}")
            
            if not os.path.exists(file_path):
                error_msg = f"FileNotFoundError: Data file not found at {file_path}"
                logger.error(error_msg)
                return error_msg
                
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                file_content = await f.read()
                response_data = json.loads(file_content)
                
        except json.JSONDecodeError as e:
            error_msg = f"JSONParseError: Failed to parse JSON file {file_path}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"FileLoadError: Unexpected error loading data from {file_path}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg

        try:
            if not isinstance(response_data, list):
                raise ValueError(f"Expected JSON array, got {type(response_data).__name__}")
            if len(response_data) == 0:
                raise ValueError("Data file contains empty dataset")
            logger.success(f"Loaded JSON data: {len(response_data)} records")
        except ValueError as e:
            error_msg = f"DataValidationError: Invalid data structure from {table_name}. {str(e)}"
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"DataProcessingError: Unexpected error processing data from {table_name}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg

        try:
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor() as executor:
                dataset_df = await loop.run_in_executor(executor, pd.DataFrame, response_data)
            
            if dataset_df.empty:
                raise ValueError("DataFrame creation resulted in empty dataset")
            logger.success(f"Created DataFrame: {dataset_df.shape}")
        except Exception as e:
            error_msg = f"DataFrameCreationError: Failed to create DataFrame from {table_name} data. Data sample: {str(response_data[:2]) if len(response_data) > 0 else 'No data'}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg

        try:
            original_dtypes = dataset_df.dtypes.to_dict()
            dataset_df = await apply_dtypes_async(dataset_df, table_name)
            logger.success(f"Applied data types for {table_name}")
        except Exception as e:
            error_msg = f"DataTypeConversionError: Failed to apply data types for {table_name}. Original dtypes: {original_dtypes}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg

        try:
            if not query.strip():
                raise ValueError("SQL query is empty or contains only whitespace")
            
            def _execute_sql():
                with duckdb.connect() as conn:
                    rel = conn.from_df(dataset_df).set_alias(table_name)
                    results_df = rel.query(virtual_table_name=table_name, sql_query=query).df()
                return results_df
            
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor() as executor:
                results_df = await loop.run_in_executor(executor, _execute_sql)
                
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
            def _serialize_results():
                return results_df.to_json(orient='records', indent=2)
            
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor() as executor:
                json_result = await loop.run_in_executor(executor, _serialize_results)
            
            if not json_result or json_result == "[]":
                logger.warning(f"Query executed successfully but returned no results")
            else:
                logger.success(f"Successfully processed {table_name}: {len(results_df)} records returned")
            return json_result
        except Exception as e:
            error_msg = f"JSONSerializationError: Failed to serialize results to JSON for {table_name}. DataFrame shape: {results_df.shape}. Details: {str(e)}"
            logger.error(error_msg)
            return error_msg

    def _run(self, table_name: str, query: str) -> str:
        """Synchronous fallback method."""
        return asyncio.run(self._arun(table_name, query))
