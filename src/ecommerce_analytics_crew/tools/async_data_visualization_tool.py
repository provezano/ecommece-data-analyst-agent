"""
Async version of data visualization tool for improved performance.

This async tool is designed to handle chart generation and file I/O operations
more efficiently by running CPU-intensive chart creation in thread pools and
using async file operations.
"""

import io
import json
import uuid
import time
import os
import asyncio
import aiofiles
from datetime import datetime
from typing import Type, Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor
import matplotlib
matplotlib.use("Agg")  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from src.config.logging_config import get_logger

logger = get_logger(__name__)

plt.style.use("default")
sns.set_palette("husl")
VALID_CHART_TYPES = {"bar", "line", "scatter", "histogram", "heatmap", "box"}


class AsyncDataVisualizationInput(BaseModel):
    """Input schema for AsyncDataVisualizationTool."""
    chart_type: str = Field(..., description="Type of chart: bar, line, scatter, histogram, heatmap, or box")
    data_json: str = Field(..., description="JSON string containing the data to visualize")
    x_column: str = Field(..., description="Column name for x-axis")
    y_column: Optional[str] = Field(None, description="Column name for y-axis (not needed for histogram)")
    title: Optional[str] = Field(None, description="Chart title")
    xlabel: Optional[str] = Field(None, description="X-axis label")
    ylabel: Optional[str] = Field(None, description="Y-axis label")


async def _validate_and_parse_data_async(data_json: str) -> List[Dict]:
    """Async version: Validate and parse JSON data into list of records."""
    def _parse_json():
        """Synchronous JSON parsing to run in thread pool."""
        try:
            data = json.loads(data_json)
            if not isinstance(data, list):
                raise ValueError("Data must be a JSON list of objects")
            if not data:
                raise ValueError("Data list is empty")
            if not all(isinstance(record, dict) for record in data):
                raise ValueError("Data must be a list of objects/dictionaries")
            logger.debug(f"Successfully parsed {len(data)} data records")
            return data
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON format: {e}")
            raise ValueError(f"Invalid JSON format: {e}")
        except Exception as e:
            logger.error(f"Data validation error: {e}")
            raise ValueError(f"Data validation error: {e}")

    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor() as executor:
        result = await loop.run_in_executor(executor, _parse_json)
    
    return result


def _find_column(records: List[Dict], target_column: str) -> str:
    """Find column with case-insensitive matching."""
    if not records:
        logger.error("No data records provided")
        raise ValueError("No data records provided")
    
    sample_record = records[0]
    target_lower = target_column.lower()
    
    if target_column in sample_record:
        logger.debug(f"Found exact column match: {target_column}")
        return target_column
    for key in sample_record.keys():
        if key.lower() == target_lower:
            logger.debug(f"Found case-insensitive column match: {key} for {target_column}")
            return key
    
    available_columns = list(sample_record.keys())
    error_msg = f"Column '{target_column}' not found. Available columns: {available_columns}"
    logger.error(error_msg)
    raise ValueError(error_msg)


def _extract_column_data(records: List[Dict], column: str) -> List:
    """Extract data for a specific column from records."""
    actual_column = _find_column(records, column)
    data = [record.get(actual_column) for record in records]
    logger.debug(f"Extracted {len(data)} values from column '{actual_column}'")
    return data


def _prepare_numeric_data(data: List, column_name: str) -> List[float]:
    """Convert data to numeric format with error handling."""
    numeric_data = []
    skipped_count = 0
    
    for i, value in enumerate(data):
        try:
            if value is None or value == "":
                skipped_count += 1
                continue
            numeric_data.append(float(value))
        except (ValueError, TypeError):
            logger.warning(f"Skipping non-numeric value '{value}' at row {i} for column '{column_name}'")
            skipped_count += 1
    
    if skipped_count > 0:
        logger.info(f"Skipped {skipped_count} non-numeric values in column '{column_name}'")
    
    if not numeric_data:
        error_msg = f"No valid numeric data found in column '{column_name}'"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    logger.debug(f"Prepared {len(numeric_data)} numeric values from column '{column_name}'")
    return numeric_data


async def _create_chart_async(chart_type: str, records: List[Dict], x_column: str, y_column: Optional[str], 
                             title: Optional[str], xlabel: Optional[str], ylabel: Optional[str]) -> bytes:
    """Async version: Create chart and return as PNG bytes."""
    
    def _create_chart_sync():
        """Synchronous chart creation to run in thread pool."""
        logger.info(f"Creating {chart_type} chart with {len(records)} data points")
        
        plt.figure(figsize=(10, 6), dpi=150)
        
        try:
            if chart_type == "bar":
                x_data = _extract_column_data(records, x_column)
                y_data = _prepare_numeric_data(_extract_column_data(records, y_column), y_column)
                
                if len(x_data) > 20:
                    logger.warning(f"Too many categories ({len(x_data)}). Showing top 20 by value.")
                    df_temp = pd.DataFrame({x_column: x_data, y_column: y_data})
                    df_temp = df_temp.nlargest(20, y_column)
                    x_data = df_temp[x_column].tolist()
                    y_data = df_temp[y_column].tolist()
                
                plt.bar(range(len(x_data)), y_data)
                plt.xticks(range(len(x_data)), x_data, rotation=45, ha='right')
                
            elif chart_type == "line":
                x_data = _extract_column_data(records, x_column)
                y_data = _prepare_numeric_data(_extract_column_data(records, y_column), y_column)
                
                plt.plot(x_data, y_data, marker='o', linewidth=2, markersize=6)
                if len(x_data) > 10:
                    plt.xticks(rotation=45, ha='right')
                    
            elif chart_type == "scatter":
                x_data = _prepare_numeric_data(_extract_column_data(records, x_column), x_column)
                y_data = _prepare_numeric_data(_extract_column_data(records, y_column), y_column)
                
                plt.scatter(x_data, y_data, alpha=0.7, s=60)
                
                correlation = pd.Series(x_data).corr(pd.Series(y_data))
                if not pd.isna(correlation):
                    plt.text(0.05, 0.95, f'r = {correlation:.3f}', 
                            transform=plt.gca().transAxes, fontsize=12,
                            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
                    logger.info(f"Added correlation coefficient: r = {correlation:.3f}")
                    
            elif chart_type == "histogram":
                x_data = _prepare_numeric_data(_extract_column_data(records, x_column), x_column)
                plt.hist(x_data, bins=min(30, len(set(x_data))), alpha=0.7, edgecolor='black')
                
            elif chart_type == "box":
                if y_column:
                    df = pd.DataFrame(records)
                    x_col = _find_column(records, x_column)
                    y_col = _find_column(records, y_column)
                    
                    df[y_col] = pd.to_numeric(df[y_col], errors='coerce')
                    df = df.dropna(subset=[y_col])
                    
                    categories = df[x_col].unique()
                    if len(categories) > 10:
                        logger.warning(f"Too many categories ({len(categories)}). Showing first 10.")
                        categories = categories[:10]
                        df = df[df[x_col].isin(categories)]
                    
                    box_data = [df[df[x_col] == cat][y_col].values for cat in categories]
                    plt.boxplot(box_data, labels=categories)
                    plt.xticks(rotation=45, ha='right')
                else:
                    x_data = _prepare_numeric_data(_extract_column_data(records, x_column), x_column)
                    plt.boxplot(x_data)
                    
            elif chart_type == "heatmap":
                df = pd.DataFrame(records)
                numeric_columns = df.select_dtypes(include=[float, int]).columns
                
                if len(numeric_columns) < 2:
                    error_msg = "Heatmap requires at least 2 numeric columns"
                    logger.error(error_msg)
                    raise ValueError(error_msg)
                    
                correlation_matrix = df[numeric_columns].corr()
                
                plt.figure(figsize=(8, 6))
                sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
                           square=True, linewidths=0.5)
            else:
                error_msg = f"Unsupported chart type: {chart_type}"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            # Apply labels and title
            if title:
                plt.title(title, fontsize=14, fontweight='bold', pad=20)
            
            if xlabel:
                plt.xlabel(xlabel, fontsize=12)
            elif chart_type != "heatmap":
                plt.xlabel(_find_column(records, x_column), fontsize=12)
                
            if ylabel and chart_type not in ["histogram", "heatmap"]:
                plt.ylabel(ylabel, fontsize=12)
            elif y_column and chart_type not in ["histogram", "heatmap"]:
                plt.ylabel(_find_column(records, y_column), fontsize=12)
            
            plt.tight_layout()
            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
            buffer.seek(0)
            png_bytes = buffer.getvalue()
            
            plt.close()
            logger.success(f"Successfully created {chart_type} chart")
            return png_bytes
            
        except Exception as e:
            plt.close()
            logger.error(f"Error creating {chart_type} chart: {str(e)}")
            raise e

    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor() as executor:
        png_bytes = await loop.run_in_executor(executor, _create_chart_sync)
    
    return png_bytes


async def _save_chart_locally_async(png_bytes: bytes, chart_type: str) -> str:
    """Async version: Save chart locally in structured folder hierarchy and return the file path."""
    try:
        base_charts_dir = "outputs/charts"
        try:
            os.makedirs(base_charts_dir, mode=0o755, exist_ok=True)
        except PermissionError:
            logger.warning(f"Cannot create base directory {base_charts_dir}, it may already exist")
        
        session_uuid = uuid.uuid4().hex[:12]
        
        session_dir = os.path.join(base_charts_dir, session_uuid)
        try:
            os.makedirs(session_dir, mode=0o755, exist_ok=True)
        except PermissionError as e:
            logger.warning(f"Permission denied creating subdirectory {session_dir}, saving to base directory: {e}")
            session_dir = base_charts_dir
            session_uuid = "direct"
        
        now = datetime.now()
        datetime_str = now.strftime("%Y%m%d_%H%M%S")
        microseconds = now.strftime("%f")[:3]
        if session_dir == base_charts_dir:
            filename = f"{chart_type}_{session_uuid}_{datetime_str}_{microseconds}.png"
        else:
            filename = f"{chart_type}_{datetime_str}_{microseconds}.png"
            
        filepath = os.path.join(session_dir, filename)
        
        # Use async file writing
        try:
            async with aiofiles.open(filepath, 'wb') as f:
                await f.write(png_bytes)
            logger.success(f"Chart saved to: {filepath}")
            return filepath
        except PermissionError as e:
            logger.warning(f"Permission denied saving to {filepath}, trying /tmp: {e}")
            temp_filename = f"chart_{chart_type}_{datetime_str}_{microseconds}.png"
            temp_filepath = os.path.join("/tmp", temp_filename)
            
            async with aiofiles.open(temp_filepath, 'wb') as f:
                await f.write(png_bytes)
            logger.success(f"Chart saved to temporary location: {temp_filepath}")
            return temp_filepath
        
    except Exception as e:
        logger.error(f"Error saving chart locally: {str(e)}")
        raise e


def async_cache_function_for_visualization_tool(args, result):
    """Custom caching logic for AsyncDataVisualizationTool."""
    # Don't cache error results
    if isinstance(result, str) and "success" in result:
        try:
            import json
            result_dict = json.loads(result)
            if not result_dict.get("success", False):
                return False
        except:
            return False
    
    # Cache based on data size and chart type - same logic as sync version
    try:
        data_json = args.get('data_json', '')
        chart_type = args.get('chart_type', '')
        
        # Don't cache very large datasets (>50KB JSON)
        if len(data_json) > 50000:
            return False
            
        # Cache common chart types that are likely to be reused
        cacheable_types = ['bar', 'line', 'scatter', 'histogram']
        if chart_type in cacheable_types:
            return True
            
        # Don't cache complex charts that are likely one-time use
        if chart_type in ['heatmap', 'box']:
            return False
            
        return True
    except Exception:
        # If we can't parse, default to not caching to be safe
        return False


class AsyncDataVisualizationTool(BaseTool):
    name: str = "async_generate_data_visualization"
    description: str = (
        "Async version: Creates data visualizations from JSON data. Supports bar charts, line plots, scatter plots, "
        "histograms, box plots, and heatmaps. Saves charts locally as PNG files. "
        "Perfect for visualizing ecommerce business analytics and sales performance data. "
        "Optimized for large datasets and CPU-intensive chart generation."
    )
    args_schema: Type[BaseModel] = AsyncDataVisualizationInput
    cache_function = async_cache_function_for_visualization_tool
    
    async def _arun(
        self, 
        chart_type: str, 
        data_json: str, 
        x_column: str, 
        y_column: Optional[str] = None,
        title: Optional[str] = None,
        xlabel: Optional[str] = None,
        ylabel: Optional[str] = None
    ) -> str:
        """
        Async version: Generate a data visualization and save it locally.
        
        Returns:
            JSON string containing the result with local file path or error details
        """
        try:
            logger.info(f"Starting async data visualization generation: {chart_type}")
            
            chart_type = chart_type.lower().strip()
            if chart_type not in VALID_CHART_TYPES:
                error_msg = f"Invalid chart type '{chart_type}'. Valid types: {sorted(VALID_CHART_TYPES)}"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            if chart_type == "histogram" and y_column:
                logger.warning("Histogram doesn't use y_column, ignoring it")
                y_column = None
            elif chart_type not in ["histogram"] and not y_column:
                error_msg = f"Chart type '{chart_type}' requires y_column"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            records = await _validate_and_parse_data_async(data_json)
            logger.info(f"Parsed {len(records)} data records")
            
            _find_column(records, x_column)
            if y_column:
                _find_column(records, y_column)
            
            logger.info(f"Creating {chart_type} chart...")
            png_bytes = await _create_chart_async(chart_type, records, x_column, y_column, title, xlabel, ylabel)
            
            local_path = await _save_chart_locally_async(png_bytes, chart_type)
            
            normalized_path = local_path.replace("\\", "/")
            if normalized_path.startswith("outputs/charts/"):
                relative_path = normalized_path.replace("outputs/charts/", "../charts/")
            else:
                logger.warning(f"Chart saved to non-standard location: {local_path}")
                relative_path = local_path
            
            result = {
                "success": True,
                "chart_type": chart_type,
                "data_points": len(records),
                "local_path": relative_path,
            }
            
            logger.success(f"Async data visualization completed successfully: {local_path}")
            return json.dumps(result, indent=2)
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Async data visualization failed: {error_msg}")
            
            error_result = {
                "success": False,
                "error": error_msg,
                "chart_type": chart_type if 'chart_type' in locals() else None
            }
            
            return json.dumps(error_result, indent=2)

    def _run(
        self, 
        chart_type: str, 
        data_json: str, 
        x_column: str, 
        y_column: Optional[str] = None,
        title: Optional[str] = None,
        xlabel: Optional[str] = None,
        ylabel: Optional[str] = None
    ) -> str:
        """Synchronous fallback method."""
        return asyncio.run(self._arun(chart_type, data_json, x_column, y_column, title, xlabel, ylabel))
