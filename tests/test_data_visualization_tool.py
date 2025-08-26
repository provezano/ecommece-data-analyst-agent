"""Tests for data visualization tool."""

import json
import os
import tempfile
from unittest.mock import patch, MagicMock
from pathlib import Path

import pytest
import pandas as pd
import matplotlib.pyplot as plt

from src.ecommerce_analytics_crew.tools.data_visualization_tool import (
    DataVisualizationTool,
    _validate_and_parse_data,
    _find_column,
    _extract_column_data,
    _prepare_numeric_data,
    _create_chart,
    _save_chart_locally,
    VALID_CHART_TYPES
)


class TestDataValidation:
    """Test cases for data validation functions."""

    def test_validate_and_parse_data_success(self, sample_json_string):
        """Test successful data validation and parsing."""
        result = _validate_and_parse_data(sample_json_string)
        
        assert isinstance(result, list)
        assert len(result) == 3
        assert all(isinstance(record, dict) for record in result)

    def test_validate_and_parse_data_invalid_json(self):
        """Test behavior with invalid JSON."""
        with pytest.raises(ValueError, match="Invalid JSON format"):
            _validate_and_parse_data("invalid json")

    def test_validate_and_parse_data_not_list(self):
        """Test behavior when JSON is not a list."""
        with pytest.raises(ValueError, match="Data must be a JSON list of objects"):
            _validate_and_parse_data('{"key": "value"}')

    def test_validate_and_parse_data_empty_list(self):
        """Test behavior with empty list."""
        with pytest.raises(ValueError, match="Data list is empty"):
            _validate_and_parse_data('[]')

    def test_validate_and_parse_data_invalid_records(self):
        """Test behavior when records are not dictionaries."""
        with pytest.raises(ValueError, match="Data must be a list of objects/dictionaries"):
            _validate_and_parse_data('["string1", "string2"]')


class TestColumnOperations:
    """Test cases for column operation functions."""

    def test_find_column_exact_match(self, sample_ecommerce_data):
        """Test finding column with exact match."""
        result = _find_column(sample_ecommerce_data, "product_category")
        assert result == "product_category"

    def test_find_column_case_insensitive(self, sample_ecommerce_data):
        """Test finding column with case-insensitive match."""
        result = _find_column(sample_ecommerce_data, "PRODUCT_CATEGORY")
        assert result == "product_category"

    def test_find_column_not_found(self, sample_ecommerce_data):
        """Test behavior when column is not found."""
        with pytest.raises(ValueError, match="Column 'nonexistent' not found"):
            _find_column(sample_ecommerce_data, "nonexistent")

    def test_find_column_empty_records(self):
        """Test behavior with empty records."""
        with pytest.raises(ValueError, match="No data records provided"):
            _find_column([], "any_column")

    def test_extract_column_data_success(self, sample_ecommerce_data):
        """Test successful column data extraction."""
        result = _extract_column_data(sample_ecommerce_data, "product_category")
        
        assert len(result) == 3
        assert result == ["Electronics", "Beauty", "Home Goods"]

    def test_prepare_numeric_data_success(self):
        """Test successful numeric data preparation."""
        data = ["1.5", "2.0", "3.5"]
        result = _prepare_numeric_data(data, "test_column")
        
        assert result == [1.5, 2.0, 3.5]

    def test_prepare_numeric_data_with_nulls(self):
        """Test numeric data preparation with null values."""
        data = ["1.5", None, "3.5", ""]
        result = _prepare_numeric_data(data, "test_column")
        
        assert result == [1.5, 3.5]

    def test_prepare_numeric_data_with_invalid(self):
        """Test numeric data preparation with invalid values."""
        data = ["1.5", "invalid", "3.5"]
        result = _prepare_numeric_data(data, "test_column")
        
        assert result == [1.5, 3.5]

    def test_prepare_numeric_data_all_invalid(self):
        """Test behavior when all values are invalid."""
        data = ["invalid", "text", "not_a_number"]
        
        with pytest.raises(ValueError, match="No valid numeric data found"):
            _prepare_numeric_data(data, "test_column")


class TestChartCreation:
    """Test cases for chart creation functions."""

    def test_create_bar_chart(self, sample_ecommerce_data):
        """Test bar chart creation."""
        png_bytes = _create_chart(
            "bar", 
            sample_ecommerce_data,
            "product_category",
            "historical_peak_performance_score",
            "Test Bar Chart",
            "Categories",
            "Performance Score"
        )
        
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0

    def test_create_line_chart(self, sample_ecommerce_data):
        """Test line chart creation."""
        png_bytes = _create_chart(
            "line",
            sample_ecommerce_data,
            "year",
            "historical_peak_performance_score",
            "Test Line Chart",
            "Year",
            "Performance Score"
        )
        
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0

    def test_create_scatter_chart(self, sample_ecommerce_data):
        """Test scatter chart creation."""
        png_bytes = _create_chart(
            "scatter",
            sample_ecommerce_data,
            "historical_avg_performance_score",
            "historical_peak_performance_score",
            "Test Scatter Chart",
            "Average Score",
            "Peak Score"
        )
        
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0

    def test_create_histogram(self, sample_ecommerce_data):
        """Test histogram creation."""
        png_bytes = _create_chart(
            "histogram",
            sample_ecommerce_data,
            "historical_peak_performance_score",
            None,
            "Test Histogram",
            "Performance Score",
            None
        )
        
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0

    def test_create_box_chart_with_category(self, sample_ecommerce_data):
        """Test box chart creation with category."""
        png_bytes = _create_chart(
            "box",
            sample_ecommerce_data,
            "product_category",
            "historical_peak_performance_score",
            "Test Box Chart",
            "Category",
            "Performance Score"
        )
        
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0

    def test_create_box_chart_single_variable(self, sample_ecommerce_data):
        """Test box chart creation with single variable."""
        png_bytes = _create_chart(
            "box",
            sample_ecommerce_data,
            "historical_peak_performance_score",
            None,
            "Test Single Box Chart",
            "Performance Score",
            None
        )
        
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0

    def test_create_heatmap(self, sample_ecommerce_data):
        """Test heatmap creation."""
        # Add more numeric columns for heatmap
        extended_data = []
        for record in sample_ecommerce_data:
            record_copy = record.copy()
            record_copy["additional_numeric"] = float(record["year"]) * 1.5
            extended_data.append(record_copy)
        
        png_bytes = _create_chart(
            "heatmap",
            extended_data,
            None,  # Not used for heatmap
            None,  # Not used for heatmap
            "Test Heatmap",
            None,
            None
        )
        
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0

    def test_create_chart_invalid_type(self, sample_ecommerce_data):
        """Test behavior with invalid chart type."""
        with pytest.raises(ValueError, match="Unsupported chart type"):
            _create_chart(
                "invalid_type",
                sample_ecommerce_data,
                "product_category",
                "historical_peak_performance_score",
                None,
                None,
                None
            )

    def test_create_heatmap_insufficient_numeric_columns(self, sample_ecommerce_data):
        """Test heatmap with insufficient numeric columns."""
        # Remove numeric columns to test error handling
        text_only_data = [
            {"category": "A", "region": "US"},
            {"category": "B", "region": "EU"}
        ]
        
        with pytest.raises(ValueError, match="Heatmap requires at least 2 numeric columns"):
            _create_chart(
                "heatmap",
                text_only_data,
                None,
                None,
                "Test Heatmap",
                None,
                None
            )


class TestFileSaving:
    """Test cases for file saving functions."""

    def test_save_chart_locally(self, charts_output_dir):
        """Test saving chart locally."""
        # Create a simple PNG bytes object
        plt.figure(figsize=(5, 3))
        plt.plot([1, 2, 3], [1, 4, 2])
        plt.title("Test Chart")
        
        import io
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        png_bytes = buffer.getvalue()
        plt.close()
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool.os.makedirs'):
            with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool.open', 
                      create=True) as mock_open:
                mock_file = MagicMock()
                mock_open.return_value.__enter__.return_value = mock_file
                
                result_path = _save_chart_locally(png_bytes, "bar")
        
        assert isinstance(result_path, str)
        assert "bar_" in result_path
        assert result_path.endswith(".png")

    def test_save_chart_locally_permission_error(self):
        """Test saving chart with permission error."""
        plt.figure(figsize=(5, 3))
        plt.plot([1, 2, 3], [1, 4, 2])
        
        import io
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        png_bytes = buffer.getvalue()
        plt.close()
        
        # Mock the first open call to raise PermissionError, but let the second one succeed
        mock_calls = [PermissionError("Permission denied"), MagicMock()]
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool.os.makedirs'):
            with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool.open', 
                      side_effect=mock_calls) as mock_open:
                # Configure the successful second call
                mock_file = MagicMock()
                mock_calls[1].return_value.__enter__.return_value = mock_file
                
                result_path = _save_chart_locally(png_bytes, "bar")
        
        # Should fallback to /tmp directory or temp location
        assert "/tmp" in result_path or "chart_bar_" in result_path
        # Verify that open was called twice (first failed, second succeeded)
        assert mock_open.call_count == 2


class TestDataVisualizationTool:
    """Test cases for DataVisualizationTool."""

    def test_data_visualization_tool_success(self, sample_json_string, charts_output_dir):
        """Test successful visualization creation."""
        tool = DataVisualizationTool()
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool._save_chart_locally') as mock_save:
            mock_save.return_value = os.path.join(charts_output_dir, "test_chart.png")
            
            result = tool._run(
                chart_type="bar",
                data_json=sample_json_string,
                x_column="product_category",
                y_column="historical_peak_performance_score",
                title="Test Chart",
                xlabel="Category",
                ylabel="Score"
            )
        
        result_data = json.loads(result)
        
        assert result_data["success"] is True
        assert result_data["chart_type"] == "bar"
        assert result_data["data_points"] == 3
        assert "local_path" in result_data

    def test_data_visualization_tool_invalid_chart_type(self, sample_json_string):
        """Test behavior with invalid chart type."""
        tool = DataVisualizationTool()
        
        result = tool._run(
            chart_type="invalid_type",
            data_json=sample_json_string,
            x_column="product_category",
            y_column="historical_peak_performance_score"
        )
        
        result_data = json.loads(result)
        
        assert result_data["success"] is False
        assert "Invalid chart type" in result_data["error"]

    def test_data_visualization_tool_missing_y_column(self, sample_json_string):
        """Test behavior when y_column is required but missing."""
        tool = DataVisualizationTool()
        
        result = tool._run(
            chart_type="bar",
            data_json=sample_json_string,
            x_column="product_category",
            y_column=None
        )
        
        result_data = json.loads(result)
        
        assert result_data["success"] is False
        assert "requires y_column" in result_data["error"]

    def test_data_visualization_tool_histogram_ignores_y_column(self, sample_json_string):
        """Test that histogram ignores y_column parameter."""
        tool = DataVisualizationTool()
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool._save_chart_locally') as mock_save:
            mock_save.return_value = "test_chart.png"
            
            result = tool._run(
                chart_type="histogram",
                data_json=sample_json_string,
                x_column="historical_peak_performance_score",
                y_column="should_be_ignored"
            )
        
        result_data = json.loads(result)
        assert result_data["success"] is True

    def test_data_visualization_tool_invalid_json(self):
        """Test behavior with invalid JSON data."""
        tool = DataVisualizationTool()
        
        result = tool._run(
            chart_type="bar",
            data_json="invalid json",
            x_column="product_category",
            y_column="historical_peak_performance_score"
        )
        
        result_data = json.loads(result)
        
        assert result_data["success"] is False
        assert "Invalid JSON format" in result_data["error"]

    def test_data_visualization_tool_column_not_found(self, sample_json_string):
        """Test behavior when specified column is not found."""
        tool = DataVisualizationTool()
        
        result = tool._run(
            chart_type="bar",
            data_json=sample_json_string,
            x_column="nonexistent_column",
            y_column="historical_peak_performance_score"
        )
        
        result_data = json.loads(result)
        
        assert result_data["success"] is False
        assert "not found" in result_data["error"]

    def test_data_visualization_tool_path_normalization(self, sample_json_string):
        """Test path normalization for different operating systems."""
        tool = DataVisualizationTool()
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool._save_chart_locally') as mock_save:
            mock_save.return_value = "outputs\\charts\\test_chart.png"  # Windows path
            
            result = tool._run(
                chart_type="bar",
                data_json=sample_json_string,
                x_column="product_category",
                y_column="historical_peak_performance_score"
            )
        
        result_data = json.loads(result)
        
        assert result_data["success"] is True
        assert "../charts/test_chart.png" in result_data["local_path"]

    def test_data_visualization_tool_exception_handling(self, sample_json_string):
        """Test exception handling in visualization tool."""
        tool = DataVisualizationTool()
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool._create_chart',
                  side_effect=Exception("Test exception")):
            result = tool._run(
                chart_type="bar",
                data_json=sample_json_string,
                x_column="product_category",
                y_column="historical_peak_performance_score"
            )
        
        result_data = json.loads(result)
        
        assert result_data["success"] is False
        assert "Test exception" in result_data["error"]


class TestValidChartTypes:
    """Test cases for chart type validation."""

    def test_valid_chart_types_constant(self):
        """Test that VALID_CHART_TYPES contains expected types."""
        expected_types = {"bar", "line", "scatter", "histogram", "heatmap", "box"}
        
        assert VALID_CHART_TYPES == expected_types

    @pytest.mark.parametrize("chart_type", ["bar", "line", "scatter", "histogram", "heatmap", "box"])
    def test_all_valid_chart_types_work(self, chart_type, sample_json_string):
        """Test that all valid chart types can be created."""
        tool = DataVisualizationTool()
        
        # Adjust parameters based on chart type
        if chart_type == "histogram":
            # Histogram needs numeric data
            x_column = "historical_peak_performance_score"
            y_column = None
        elif chart_type == "scatter":
            # Scatter plot needs numeric data for both axes
            x_column = "historical_avg_performance_score"
            y_column = "historical_peak_performance_score"
        elif chart_type == "heatmap":
            # For heatmap, we need data with multiple numeric columns
            heatmap_data = [
                {"cat": "A", "val1": 1.0, "val2": 2.0, "val3": 3.0},
                {"cat": "B", "val1": 2.0, "val2": 3.0, "val3": 4.0}
            ]
            sample_json_string = json.dumps(heatmap_data)
            x_column = "val1"  # This will be ignored by heatmap logic
            y_column = "val2"  # Heatmap requires y_column to be set even though it's not used
        else:
            # For bar, line, box charts - can use categorical x and numeric y
            x_column = "product_category"
            y_column = "historical_peak_performance_score"
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool._save_chart_locally') as mock_save:
            mock_save.return_value = f"test_{chart_type}_chart.png"
            
            result = tool._run(
                chart_type=chart_type,
                data_json=sample_json_string,
                x_column=x_column,
                y_column=y_column
            )
        
        result_data = json.loads(result)
        assert result_data["success"] is True
        assert result_data["chart_type"] == chart_type


class TestIntegration:
    """Integration tests for data visualization tool."""

    def test_end_to_end_workflow(self, sample_ecommerce_data, charts_output_dir):
        """Test complete end-to-end visualization workflow."""
        tool = DataVisualizationTool()
        
        # Convert sample data to JSON string
        json_data = json.dumps(sample_ecommerce_data)
        
        with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool.os.makedirs'):
            with patch('src.ecommerce_analytics_crew.tools.data_visualization_tool.open', 
                      create=True) as mock_open:
                mock_file = MagicMock()
                mock_open.return_value.__enter__.return_value = mock_file
                
                result = tool._run(
                    chart_type="bar",
                    data_json=json_data,
                    x_column="product_category",
                    y_column="historical_peak_performance_score",
                    title="Sales Performance by Category",
                    xlabel="Product Category",
                    ylabel="Performance Score"
                )
        
        result_data = json.loads(result)
        
        # Verify all expected fields are present
        assert result_data["success"] is True
        assert result_data["chart_type"] == "bar"
        assert result_data["data_points"] == len(sample_ecommerce_data)
        assert "local_path" in result_data
        
        # Verify file was "written" (mocked)
        mock_file.write.assert_called_once()

    def test_error_recovery_workflow(self, sample_json_string):
        """Test error recovery in visualization workflow."""
        tool = DataVisualizationTool()
        
        # Test with various error conditions
        error_conditions = [
            ("invalid_chart_type", "product_category", "historical_peak_performance_score"),
            ("bar", "nonexistent_column", "historical_peak_performance_score"),
            ("bar", "product_category", "nonexistent_column"),
        ]
        
        for chart_type, x_col, y_col in error_conditions:
            result = tool._run(
                chart_type=chart_type,
                data_json=sample_json_string,
                x_column=x_col,
                y_column=y_col
            )
            
            result_data = json.loads(result)
            assert result_data["success"] is False
            assert "error" in result_data
