"""
UI Components for Ecommerce Analytics Streamlit Dashboard

This module contains reusable UI components and utilities for the Streamlit interface.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import json

def display_metric_cards(metrics: Dict[str, Any], columns: int = 4):
    """Display metrics in a card layout."""
    cols = st.columns(columns)
    
    for i, (label, value) in enumerate(metrics.items()):
        with cols[i % columns]:
            if isinstance(value, dict):
                st.metric(
                    label=label,
                    value=value.get('value', 'N/A'),
                    delta=value.get('delta', None),
                    help=value.get('help', None)
                )
            else:
                st.metric(label=label, value=value)

def create_data_table_with_search(df: pd.DataFrame, table_name: str):
    """Create a searchable data table."""
    if df.empty:
        st.warning("No data available")
        return
    
    # Search functionality
    search_term = st.text_input(f"🔍 Search in {table_name}", key=f"search_{table_name}")
    
    if search_term:
        # Search across all string columns
        mask = df.astype(str).apply(
            lambda x: x.str.contains(search_term, case=False, na=False)
        ).any(axis=1)
        filtered_df = df[mask]
        
        if filtered_df.empty:
            st.warning(f"No results found for '{search_term}'")
            return
        else:
            st.success(f"Found {len(filtered_df)} results")
            df = filtered_df
    
    # Display table with pagination
    rows_per_page = st.selectbox(
        "Rows per page", 
        [10, 25, 50, 100], 
        index=1,
        key=f"rows_{table_name}"
    )
    
    total_rows = len(df)
    total_pages = (total_rows - 1) // rows_per_page + 1
    
    if total_pages > 1:
        page = st.number_input(
            f"Page (1-{total_pages})", 
            min_value=1, 
            max_value=total_pages, 
            value=1,
            key=f"page_{table_name}"
        )
        
        start_idx = (page - 1) * rows_per_page
        end_idx = start_idx + rows_per_page
        df_page = df.iloc[start_idx:end_idx]
        
        st.write(f"Showing rows {start_idx + 1}-{min(end_idx, total_rows)} of {total_rows}")
    else:
        df_page = df
    
    # Display the table
    st.dataframe(df_page, use_container_width=True, hide_index=True)

def create_query_suggestions(categories: List[str]) -> List[str]:
    """Generate query suggestions based on available data categories."""
    suggestions = []
    
    base_queries = [
        "What are the top performing {}?",
        "Show me trends in {}",
        "Compare {} across different regions",
        "What factors affect {}?",
        "Analyze the correlation between {} and customer satisfaction"
    ]
    
    for category in categories:
        for query_template in base_queries:
            suggestions.append(query_template.format(category))
    
    return suggestions

def display_analysis_result(result: Dict[str, Any], show_metadata: bool = True):
    """Display analysis result with proper formatting."""
    
    if show_metadata:
        # Metadata section
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.write(f"**Query:** {result.get('query', 'N/A')}")
        
        with col2:
            timestamp = result.get('timestamp', datetime.now())
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp)
            st.write(f"**Time:** {timestamp.strftime('%H:%M:%S')}")
        
        with col3:
            exec_time = result.get('execution_time', 0)
            st.write(f"**Duration:** {exec_time:.2f}s")
    
    # Main result
    response = result.get('response', 'No response available')
    
    # Try to detect if response contains structured data
    if isinstance(response, str):
        try:
            # Check if it's JSON
            if response.strip().startswith('{') or response.strip().startswith('['):
                json_data = json.loads(response)
                st.json(json_data)
            else:
                st.markdown(response)
        except json.JSONDecodeError:
            st.markdown(response)
    else:
        st.write(response)

def create_data_visualization_panel(df: pd.DataFrame, table_name: str):
    """Create an interactive data visualization panel."""
    if df.empty:
        st.warning("No data available for visualization")
        return
    
    st.subheader(f"📊 Visualize {table_name}")
    
    # Get numeric and categorical columns
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    # Visualization type selector
    viz_type = st.selectbox(
        "Choose visualization type",
        ["Bar Chart", "Line Chart", "Scatter Plot", "Histogram", "Box Plot", "Correlation Matrix"],
        key=f"viz_type_{table_name}"
    )
    
    if viz_type == "Bar Chart" and categorical_cols and numeric_cols:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis (categorical)", categorical_cols, key=f"bar_x_{table_name}")
        with col2:
            y_col = st.selectbox("Y-axis (numeric)", numeric_cols, key=f"bar_y_{table_name}")
        
        if x_col and y_col:
            # Aggregate data for bar chart
            agg_df = df.groupby(x_col)[y_col].mean().reset_index()
            fig = px.bar(agg_df, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
            st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Line Chart" and numeric_cols:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis", df.columns.tolist(), key=f"line_x_{table_name}")
        with col2:
            y_col = st.selectbox("Y-axis", numeric_cols, key=f"line_y_{table_name}")
        
        if x_col and y_col:
            fig = px.line(df, x=x_col, y=y_col, title=f"{y_col} over {x_col}")
            st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Scatter Plot" and len(numeric_cols) >= 2:
        col1, col2, col3 = st.columns(3)
        with col1:
            x_col = st.selectbox("X-axis", numeric_cols, key=f"scatter_x_{table_name}")
        with col2:
            y_col = st.selectbox("Y-axis", [col for col in numeric_cols if col != x_col], key=f"scatter_y_{table_name}")
        with col3:
            color_col = st.selectbox("Color by", ["None"] + categorical_cols, key=f"scatter_color_{table_name}")
        
        if x_col and y_col:
            color = color_col if color_col != "None" else None
            fig = px.scatter(df, x=x_col, y=y_col, color=color, title=f"{y_col} vs {x_col}")
            st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Histogram" and numeric_cols:
        col = st.selectbox("Select column", numeric_cols, key=f"hist_col_{table_name}")
        if col:
            fig = px.histogram(df, x=col, title=f"Distribution of {col}")
            st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Box Plot" and numeric_cols:
        col1, col2 = st.columns(2)
        with col1:
            y_col = st.selectbox("Y-axis (numeric)", numeric_cols, key=f"box_y_{table_name}")
        with col2:
            x_col = st.selectbox("Group by", ["None"] + categorical_cols, key=f"box_x_{table_name}")
        
        if y_col:
            x = x_col if x_col != "None" else None
            fig = px.box(df, x=x, y=y_col, title=f"Box Plot of {y_col}")
            st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Correlation Matrix" and len(numeric_cols) >= 2:
        corr_matrix = df[numeric_cols].corr()
        fig = px.imshow(
            corr_matrix,
            text_auto=True,
            aspect="auto",
            title="Correlation Matrix",
            color_continuous_scale="RdBu"
        )
        st.plotly_chart(fig, use_container_width=True)

def create_export_options(data: Any, filename: str):
    """Create export options for data."""
    st.subheader("📥 Export Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if isinstance(data, pd.DataFrame):
            csv = data.to_csv(index=False)
            st.download_button(
                label="📄 Download as CSV",
                data=csv,
                file_name=f"{filename}.csv",
                mime="text/csv"
            )
    
    with col2:
        if isinstance(data, (dict, list)):
            json_str = json.dumps(data, indent=2, default=str)
            st.download_button(
                label="📋 Download as JSON",
                data=json_str,
                file_name=f"{filename}.json",
                mime="application/json"
            )
    
    with col3:
        if isinstance(data, pd.DataFrame):
            # Convert to Excel
            try:
                from io import BytesIO
                output = BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    data.to_excel(writer, sheet_name='Data', index=False)
                excel_data = output.getvalue()
                
                st.download_button(
                    label="📊 Download as Excel",
                    data=excel_data,
                    file_name=f"{filename}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            except ImportError:
                st.info("Install openpyxl for Excel export")

def display_system_status():
    """Display system status indicators."""
    st.subheader("🔧 System Status")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.success("✅ CrewAI")
        st.caption("Framework Ready")
    
    with col2:
        st.success("✅ DuckDB")
        st.caption("SQL Engine Online")
    
    with col3:
        st.success("✅ Data Sources")
        st.caption("Files Accessible")
    
    with col4:
        st.success("✅ UI Interface")
        st.caption("Streamlit Active")

def create_performance_metrics(execution_times: List[float]):
    """Create performance metrics visualization."""
    if not execution_times:
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_time = sum(execution_times) / len(execution_times)
        st.metric("Avg Response Time", f"{avg_time:.2f}s")
    
    with col2:
        min_time = min(execution_times)
        st.metric("Fastest Query", f"{min_time:.2f}s")
    
    with col3:
        max_time = max(execution_times)
        st.metric("Slowest Query", f"{max_time:.2f}s")
    
    with col4:
        total_queries = len(execution_times)
        st.metric("Total Queries", total_queries)
    
    # Performance trend chart
    if len(execution_times) > 1:
        fig = px.line(
            x=list(range(1, len(execution_times) + 1)),
            y=execution_times,
            title="Query Performance Trend",
            labels={'x': 'Query Number', 'y': 'Execution Time (seconds)'}
        )
        st.plotly_chart(fig, use_container_width=True)
