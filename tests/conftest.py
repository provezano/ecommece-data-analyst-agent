"""Pytest configuration and shared fixtures."""

import json
import os
import tempfile
from pathlib import Path
from typing import Dict, List, Any

import pytest
import pandas as pd


@pytest.fixture
def sample_ecommerce_data() -> List[Dict[str, Any]]:
    """Sample ecommerce data for testing."""
    return [
        {
            "product_category": "Electronics",
            "customer_region": "North America",
            "region_code": "US",
            "historical_peak_performance_score": 85.5,
            "historical_avg_performance_score": 72.3,
            "year": 2024,
            "is_current_sales_period": "true",
            "is_past_sales_period": "false",
            "is_upcoming_sales_period": "false"
        },
        {
            "product_category": "Beauty",
            "customer_region": "Europe",
            "region_code": "EU",
            "historical_peak_performance_score": 78.2,
            "historical_avg_performance_score": 65.8,
            "year": 2024,
            "is_current_sales_period": "true",
            "is_past_sales_period": "false",
            "is_upcoming_sales_period": "false"
        },
        {
            "product_category": "Home Goods",
            "customer_region": "Asia",
            "region_code": "CN",
            "historical_peak_performance_score": 92.1,
            "historical_avg_performance_score": 68.7,
            "year": 2024,
            "is_current_sales_period": "true",
            "is_past_sales_period": "false",
            "is_upcoming_sales_period": "false"
        }
    ]


@pytest.fixture
def sample_customer_engagement_data() -> List[Dict[str, Any]]:
    """Sample customer engagement data for testing."""
    return [
        {
            "product_category": "Electronics",
            "region_code": "RU",
            "customer_region": "Eastern Europe",
            "year": 2024,
            "historical_avg_engagement_score": 33.1,
            "current_year_avg_engagement_score": 29.8,
            "is_current_sales_period": "true",
            "is_most_recent_sales_period": "false",
            "is_upcoming_sales_period": "false",
            "is_just_ended_sales_period": "false"
        },
        {
            "product_category": "Beauty",
            "region_code": "US",
            "customer_region": "North America",
            "year": 2024,
            "historical_avg_engagement_score": 45.2,
            "current_year_avg_engagement_score": 48.1,
            "is_current_sales_period": "true",
            "is_most_recent_sales_period": "false",
            "is_upcoming_sales_period": "false",
            "is_just_ended_sales_period": "false"
        }
    ]


@pytest.fixture
def sample_daily_sales_data() -> List[Dict[str, Any]]:
    """Sample daily sales data for testing."""
    return [
        {
            "product_category": "Luxury Goods",
            "customer_region": "South America",
            "historical_daily_sales_k": 13.4,
            "current_daily_sales_k": 6.4,
            "upper_bound_sales": 20.4,
            "lower_bound_sales": 6.4,
            "date": "2025-01-01",
            "promo_day_status": "Promotion Active"
        },
        {
            "product_category": "Luxury Goods",
            "customer_region": "South America",
            "historical_daily_sales_k": 13.9,
            "current_daily_sales_k": 6.3,
            "upper_bound_sales": 20.0,
            "lower_bound_sales": 7.8,
            "date": "2025-01-02",
            "promo_day_status": "Promotion Active"
        }
    ]


@pytest.fixture
def temp_json_file(sample_ecommerce_data) -> str:
    """Create a temporary JSON file with sample data."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(sample_ecommerce_data, f)
        return f.name


@pytest.fixture
def temp_data_dir(sample_ecommerce_data, sample_customer_engagement_data, sample_daily_sales_data):
    """Create a temporary directory with sample data files."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create sample data files
        files = {
            "global_sales_performance_overview.json": sample_ecommerce_data,
            "customer_engagement_by_region.json": sample_customer_engagement_data,
            "daily_sales_performance_trends.json": sample_daily_sales_data
        }
        
        for filename, data in files.items():
            filepath = Path(temp_dir) / filename
            with open(filepath, 'w') as f:
                json.dump(data, f)
        
        yield temp_dir


@pytest.fixture
def mock_data_sources(temp_data_dir):
    """Mock DATA_SOURCES configuration for testing."""
    return {
        "global_sales_performance_overview": {
            "file_path": os.path.join(temp_data_dir, "global_sales_performance_overview.json"),
            "description": "Global sales performance metrics by product category and region",
            "columns": [
                "product_category", "customer_region", "region_code", 
                "historical_peak_performance_score", "historical_avg_performance_score", 
                "year", "is_current_sales_period", "is_past_sales_period", "is_upcoming_sales_period"
            ]
        },
        "customer_engagement_by_region": {
            "file_path": os.path.join(temp_data_dir, "customer_engagement_by_region.json"),
            "description": "Customer engagement scores by region and product category",
            "columns": [
                "product_category", "region_code", "customer_region", "year",
                "historical_avg_engagement_score", "current_year_avg_engagement_score",
                "is_current_sales_period", "is_most_recent_sales_period",
                "is_upcoming_sales_period", "is_just_ended_sales_period"
            ]
        }
    }


@pytest.fixture
def sample_dataframe(sample_ecommerce_data) -> pd.DataFrame:
    """Create a pandas DataFrame from sample data."""
    return pd.DataFrame(sample_ecommerce_data)


@pytest.fixture
def charts_output_dir():
    """Create a temporary directory for chart outputs."""
    with tempfile.TemporaryDirectory() as temp_dir:
        charts_dir = Path(temp_dir) / "outputs" / "charts"
        charts_dir.mkdir(parents=True, exist_ok=True)
        yield str(charts_dir)


@pytest.fixture(autouse=True)
def cleanup_matplotlib():
    """Cleanup matplotlib figures after each test."""
    yield
    import matplotlib.pyplot as plt
    plt.close('all')


@pytest.fixture
def sample_json_string(sample_ecommerce_data) -> str:
    """Sample data as JSON string for testing."""
    return json.dumps(sample_ecommerce_data)
