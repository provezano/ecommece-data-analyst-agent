"""Tests for ecommerce data analysis tools."""

import json
import os
import tempfile
from unittest.mock import patch, MagicMock

import pytest
import pandas as pd
import duckdb

from src.ecommerce_analytics_crew.tools.ecommerce_data_analysis import (
    ListAvailableTablesTool,
    GetTableSchemaTool,
    FetchAndQueryDatasetTool,
    apply_dtypes,
    DATA_SOURCES,
    TABLE_SCHEMAS
)


class TestListAvailableTablesTool:
    """Test cases for ListAvailableTablesTool."""

    def test_list_available_tables_success(self, mock_data_sources):
        """Test successful listing of available tables."""
        tool = ListAvailableTablesTool()
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', mock_data_sources):
            result = tool._run()
        
        # Parse the JSON result
        result_data = json.loads(result)
        
        assert "global_sales_performance_overview" in result_data
        assert "customer_engagement_by_region" in result_data
        assert result_data["global_sales_performance_overview"]["description"] == "Global sales performance metrics by product category and region"

    def test_list_available_tables_empty_data_sources(self):
        """Test behavior with empty DATA_SOURCES."""
        tool = ListAvailableTablesTool()
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', {}):
            result = tool._run()
        
        assert "DataSourceError: DATA_SOURCES dictionary is empty or None" in result

    def test_list_available_tables_invalid_data_sources(self):
        """Test behavior with invalid DATA_SOURCES structure."""
        tool = ListAvailableTablesTool()
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', "invalid"):
            result = tool._run()
        
        assert "DataSourceError: DATA_SOURCES should be a dictionary" in result

    def test_list_available_tables_missing_fields(self):
        """Test behavior with missing required fields in data sources."""
        tool = ListAvailableTablesTool()
        invalid_sources = {
            "test_table": {
                "file_path": "test.json",
                # Missing description and columns
            }
        }
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', invalid_sources):
            result = tool._run()
        
        assert "DataSourceFieldError" in result


class TestGetTableSchemaTool:
    """Test cases for GetTableSchemaTool."""

    def test_get_table_schema_success(self):
        """Test successful schema retrieval."""
        tool = GetTableSchemaTool()
        
        # Use a known table from TABLE_SCHEMAS
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {
            "test_table": [
                {"column": "test_col", "type": "Categorical", "dtype": "category", "description": "Test column"}
            ]
        }):
            result = tool._run("test_table")
        
        # Parse the JSON result
        result_data = json.loads(result)
        
        assert len(result_data) == 1
        assert result_data[0]["column"] == "test_col"
        assert result_data[0]["type"] == "Categorical"

    def test_get_table_schema_table_not_found(self):
        """Test behavior when table is not found."""
        tool = GetTableSchemaTool()
        
        result = tool._run("nonexistent_table")
        
        assert "SchemaNotFoundError" in result
        assert "nonexistent_table" in result

    def test_get_table_schema_empty_table_name(self):
        """Test behavior with empty table name."""
        tool = GetTableSchemaTool()
        
        result = tool._run("")
        
        assert "TableNameError: Table name cannot be empty" in result

    def test_get_table_schema_invalid_table_name_type(self):
        """Test behavior with invalid table name type."""
        tool = GetTableSchemaTool()
        
        result = tool._run(123)
        
        assert "TableNameError: Table name must be a string" in result


class TestFetchAndQueryDatasetTool:
    """Test cases for FetchAndQueryDatasetTool."""

    def test_fetch_and_query_success(self, mock_data_sources, sample_ecommerce_data):
        """Test successful data fetching and querying."""
        tool = FetchAndQueryDatasetTool()
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', mock_data_sources):
            with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {
                "global_sales_performance_overview": [
                    {"column": "product_category", "dtype": "category"},
                    {"column": "historical_peak_performance_score", "dtype": "float64"}
                ]
            }):
                result = tool._run(
                    "global_sales_performance_overview",
                    "SELECT product_category, COUNT(*) as count FROM global_sales_performance_overview GROUP BY product_category"
                )
        
        # Parse the JSON result
        result_data = json.loads(result)
        
        assert isinstance(result_data, list)
        assert len(result_data) > 0

    def test_fetch_and_query_table_not_found(self):
        """Test behavior when table is not found."""
        tool = FetchAndQueryDatasetTool()
        
        result = tool._run("nonexistent_table", "SELECT * FROM test")
        
        assert "TableNotFoundError" in result

    def test_fetch_and_query_file_not_found(self, mock_data_sources):
        """Test behavior when data file doesn't exist."""
        tool = FetchAndQueryDatasetTool()
        
        # Create mock data sources with non-existent file
        invalid_sources = {
            "test_table": {
                "file_path": "/nonexistent/path.json",
                "description": "Test table",
                "columns": ["col1", "col2"]
            }
        }
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', invalid_sources):
            result = tool._run("test_table", "SELECT * FROM test_table")
        
        assert "FileNotFoundError" in result

    def test_fetch_and_query_invalid_json(self, temp_data_dir):
        """Test behavior with invalid JSON file."""
        tool = FetchAndQueryDatasetTool()
        
        # Create invalid JSON file
        invalid_json_file = os.path.join(temp_data_dir, "invalid.json")
        with open(invalid_json_file, 'w') as f:
            f.write("invalid json content")
        
        invalid_sources = {
            "test_table": {
                "file_path": invalid_json_file,
                "description": "Test table",
                "columns": ["col1", "col2"]
            }
        }
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', invalid_sources):
            result = tool._run("test_table", "SELECT * FROM test_table")
        
        assert "JSONParseError" in result

    def test_fetch_and_query_empty_query(self, mock_data_sources):
        """Test behavior with empty SQL query."""
        tool = FetchAndQueryDatasetTool()
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', mock_data_sources):
            result = tool._run("global_sales_performance_overview", "")
        
        assert "SQL query is empty" in result

    def test_fetch_and_query_invalid_sql(self, mock_data_sources):
        """Test behavior with invalid SQL query."""
        tool = FetchAndQueryDatasetTool()
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', mock_data_sources):
            with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {}):
                result = tool._run("global_sales_performance_overview", "INVALID SQL QUERY")
        
        assert "SQLExecutionError" in result


class TestApplyDtypes:
    """Test cases for apply_dtypes function."""

    def test_apply_dtypes_success(self, sample_dataframe):
        """Test successful data type application."""
        schema = [
            {"column": "product_category", "dtype": "category"},
            {"column": "historical_peak_performance_score", "dtype": "float64"},
            {"column": "year", "dtype": "Int64"}
        ]
        
        result_df = apply_dtypes(sample_dataframe, "test_table")
        
        # Check that function returns a DataFrame
        assert isinstance(result_df, pd.DataFrame)
        assert not result_df.empty

    def test_apply_dtypes_none_dataframe(self):
        """Test behavior with None DataFrame."""
        with pytest.raises(ValueError, match="DataFrameNoneError"):
            apply_dtypes(None, "test_table")

    def test_apply_dtypes_empty_dataframe(self):
        """Test behavior with empty DataFrame."""
        empty_df = pd.DataFrame()
        
        with pytest.raises(ValueError, match="DataFrameEmptyError"):
            apply_dtypes(empty_df, "test_table")

    def test_apply_dtypes_invalid_dataframe_type(self):
        """Test behavior with invalid DataFrame type."""
        with pytest.raises(TypeError, match="DataFrameTypeError"):
            apply_dtypes("not_a_dataframe", "test_table")

    def test_apply_dtypes_no_schema(self, sample_dataframe):
        """Test behavior when no schema is found."""
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {}):
            result_df = apply_dtypes(sample_dataframe, "nonexistent_table")
        
        # Should return original DataFrame when no schema found
        assert isinstance(result_df, pd.DataFrame)
        pd.testing.assert_frame_equal(result_df, sample_dataframe)

    def test_apply_dtypes_boolean_conversion(self):
        """Test boolean data type conversion."""
        df = pd.DataFrame({
            "bool_col": ["true", "false", "true"],
            "other_col": [1, 2, 3]
        })
        
        schema = [{"column": "bool_col", "dtype": "boolean"}]
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {"test": schema}):
            result_df = apply_dtypes(df, "test")
        
        assert result_df["bool_col"].dtype == "boolean"

    def test_apply_dtypes_numeric_conversion(self):
        """Test numeric data type conversion."""
        df = pd.DataFrame({
            "float_col": ["1.5", "2.5", "3.5"],
            "int_col": ["1", "2", "3"]
        })
        
        schema = [
            {"column": "float_col", "dtype": "float64"},
            {"column": "int_col", "dtype": "Int64"}
        ]
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {"test": schema}):
            result_df = apply_dtypes(df, "test")
        
        assert result_df["float_col"].dtype == "float64"
        assert result_df["int_col"].dtype == "Int64"

    def test_apply_dtypes_column_not_found(self, sample_dataframe):
        """Test behavior when column from schema is not found in DataFrame."""
        schema = [{"column": "nonexistent_column", "dtype": "category"}]
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {"test": schema}):
            # Should not raise an error, just log a warning
            result_df = apply_dtypes(sample_dataframe, "test")
        
        assert isinstance(result_df, pd.DataFrame)

    def test_apply_dtypes_conversion_error(self, sample_dataframe):
        """Test behavior when data type conversion fails."""
        # Try to convert string to numeric (should handle gracefully)
        schema = [{"column": "product_category", "dtype": "float64"}]
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', {"test": schema}):
            # Should not raise an error, just log warnings
            result_df = apply_dtypes(sample_dataframe, "test")
        
        assert isinstance(result_df, pd.DataFrame)


class TestIntegration:
    """Integration tests for ecommerce data analysis tools."""

    def test_full_workflow(self, mock_data_sources, sample_ecommerce_data):
        """Test full workflow: list tables -> get schema -> fetch and query."""
        # List available tables
        list_tool = ListAvailableTablesTool()
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', mock_data_sources):
            tables_result = list_tool._run()
        
        tables_data = json.loads(tables_result)
        assert "global_sales_performance_overview" in tables_data
        
        # Get table schema
        schema_tool = GetTableSchemaTool()
        mock_schema = [
            {"column": "product_category", "type": "Categorical", "dtype": "category"},
            {"column": "historical_peak_performance_score", "type": "Numerical", "dtype": "float64"}
        ]
        
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', 
                  {"global_sales_performance_overview": mock_schema}):
            schema_result = schema_tool._run("global_sales_performance_overview")
        
        schema_data = json.loads(schema_result)
        assert len(schema_data) == 2
        assert schema_data[0]["column"] == "product_category"
        
        # Fetch and query data
        query_tool = FetchAndQueryDatasetTool()
        with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.DATA_SOURCES', mock_data_sources):
            with patch('src.ecommerce_analytics_crew.tools.ecommerce_data_analysis.TABLE_SCHEMAS', 
                      {"global_sales_performance_overview": mock_schema}):
                query_result = query_tool._run(
                    "global_sales_performance_overview",
                    "SELECT product_category FROM global_sales_performance_overview LIMIT 1"
                )
        
        query_data = json.loads(query_result)
        assert isinstance(query_data, list)
        if query_data:  # If data exists
            assert "product_category" in query_data[0]

    def test_error_handling_chain(self):
        """Test error handling across multiple tool calls."""
        # Test with invalid table name
        list_tool = ListAvailableTablesTool()
        schema_tool = GetTableSchemaTool()
        query_tool = FetchAndQueryDatasetTool()
        
        # Each tool should handle errors gracefully
        schema_result = schema_tool._run("invalid_table")
        assert "SchemaNotFoundError" in schema_result
        
        query_result = query_tool._run("invalid_table", "SELECT * FROM invalid_table")
        assert "TableNotFoundError" in query_result
