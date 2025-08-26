#!/usr/bin/env python
"""
Streamlit UI for Ecommerce Analytics - Clean & Minimalist Interface

A simple, focused interface for asking questions about ecommerce data.
"""

import streamlit as st
import json
import pandas as pd
from datetime import datetime
import time
import asyncio
import os
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple

from ecommerce_analytics_crew.crew import EcommerceCrew
from src.config.logging_config import (
    configure_streamlit_logging,
    get_logger
)
from src.config.data_config import DATA_SOURCES

logger = get_logger(__name__)

st.set_page_config(
    page_title="Ecommerce Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

def initialize_session_state():
    """Initialize essential session state variables."""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'use_async' not in st.session_state:
        st.session_state.use_async = True
    if 'crew_instance' not in st.session_state:
        st.session_state.crew_instance = None

@st.cache_resource  
def get_crew_instance_async() -> EcommerceCrew:
    """Get or create an async crew instance with caching."""
    return EcommerceCrew(use_async_tools=True)

@st.cache_resource
def get_crew_instance_sync() -> EcommerceCrew:
    """Get or create a sync crew instance with caching."""
    return EcommerceCrew(use_async_tools=False)

def get_crew_instance(use_async: bool = True) -> EcommerceCrew:
    """Get the appropriate crew instance based on async setting."""
    if use_async:
        return get_crew_instance_async()
    else:
        return get_crew_instance_sync()

def extract_image_paths(response_text: str) -> Dict[str, str]:
    """
    Extracts image paths from the crew response text using a robust pattern
    that focuses on the path structure. Returns a mapping of the original
    found path to a normalized, project-relative path.
    """
    pattern = r'((?:\.\.[/\\]|outputs[/\\])charts[/\\][a-f0-9]+[/\\][^"\s,)<>]+?\.(?:png|jpg|jpeg|svg))'
    
    path_map = {}
    matches = re.findall(pattern, response_text, re.IGNORECASE)
    for original_path in matches:
        normalized_path = original_path.replace('\\', '/').strip()
        if '../charts/' in normalized_path:
            normalized_path = normalized_path.replace('../charts/', 'outputs/charts/')
        
        if original_path not in path_map:
            path_map[original_path] = normalized_path

    logger.info(f"Extracted {len(path_map)} unique image paths using robust pattern.")
    if len(path_map) == 0:
        logger.warning("Robust pattern could not find any image paths in the response text.")
    return path_map


def get_absolute_image_path(relative_path: str) -> str:
    """Convert relative image path to absolute path from Streamlit app perspective."""
    streamlit_file_path = Path(__file__).resolve()
    project_root = streamlit_file_path.parent.parent.parent
    
    relative_path = relative_path.replace('\\', '/')
    
    absolute_path = project_root / relative_path
    
    logger.debug(f"Path resolution: {relative_path} -> {absolute_path}")
    logger.debug(f"Streamlit app path: {streamlit_file_path}")
    logger.debug(f"Project root: {project_root}")
    logger.debug(f"File exists: {absolute_path.exists()}")
    
    return str(absolute_path)


def display_response_with_inline_images(response_text: str, image_path_map: Dict[str, str]):
    """Display response text with images embedded inline where paths are referenced."""
    if not image_path_map:
        st.markdown(response_text)
        return
    
    ordered_original_paths = list(image_path_map.keys())
    
    placeholders = {original_path: f"[CHART-{i}]" for i, original_path in enumerate(ordered_original_paths)}
    
    processed_text = response_text
    for original_path, placeholder in placeholders.items():
        processed_text = re.sub(re.escape(original_path), placeholder, processed_text, flags=re.IGNORECASE)

    placeholder_pattern = r'(' + '|'.join(re.escape(p) for p in placeholders.values()) + r')'
    parts = re.split(placeholder_pattern, processed_text)
    
    placeholder_to_normalized = {
        f"[CHART-{i}]": image_path_map[original] for i, original in enumerate(ordered_original_paths)
    }

    for part in parts:
        if part in placeholder_to_normalized:
            normalized_path = placeholder_to_normalized[part]
            abs_path = get_absolute_image_path(normalized_path)
            if os.path.exists(abs_path):
                st.image(abs_path, caption=f"📊 {os.path.basename(normalized_path)}", use_container_width=True)
            else:
                st.error(f"❌ Image not found: {normalized_path}")
        elif part.strip():
            st.markdown(part)


def process_response_with_images(response_text: str) -> str:
    """This function is now a passthrough, as path handling is done at display time."""
    image_paths = extract_image_paths(response_text)
    if 'current_images' not in st.session_state:
        st.session_state.current_images = {}
    st.session_state.current_images = image_paths
    
    processed_response = response_text
    lines_to_clean = [
        r'Chart saved to:.*',
        r'.*visualization completed successfully:.*',
        r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \| SUCCESS.*'
    ]
    
    for pattern in lines_to_clean:
        processed_response = re.sub(pattern, '', processed_response, flags=re.IGNORECASE | re.MULTILINE)
    
    processed_response = re.sub(r'\n\s*\n', '\n\n', processed_response).strip()
    return processed_response


def create_main_interface():
    """Create the main interface with sidebar and tabs."""
    
    create_sidebar()
    
    st.title("🛒 Ecommerce Analytics")
    st.markdown("*Intelligent data analysis powered by CrewAI*")
    
    tab1, tab2 = st.tabs(["💬 Analytics Chat", "📊 Data Sources"])
    
    with tab1:
        create_chat_tab()
    
    with tab2:
        create_data_info_tab()

def create_sidebar():
    """Create the left sidebar with settings and quick start."""
    with st.sidebar:
        st.header("⚙️ Settings")
        
        use_async = st.checkbox(
            "Enable Async Processing", 
            value=st.session_state.get('use_async_setting', True),
            help="Use async execution for better performance. Recommended for most queries."
        )
        st.session_state.use_async_setting = use_async
        
        if use_async:
            st.success("⚡ Async mode enabled")
        else:
            st.warning("🐌 Sync mode active")
        
        st.subheader("📊 Display Options")
        
        show_debug = st.checkbox(
            "Show Debug Information",
            value=st.session_state.get('show_debug', False),
            help="Display technical details and original responses"
        )
        st.session_state.show_debug = show_debug
        
        auto_expand_latest = st.checkbox(
            "Auto-expand Latest Result",
            value=st.session_state.get('auto_expand_latest', True),
            help="Automatically expand the most recent analysis result"
        )
        st.session_state.auto_expand_latest = auto_expand_latest
        
        st.divider()
        
        st.header("💡 Quick Start")
        
        example_questions = [
            "What product category has the highest sales performance?",
            "How does North America compare to other regions?", 
            "What regions have the highest churn risk?",
            "How do promotions impact daily sales?",
            "Which regions show stable engagement?"
        ]
        
        st.markdown("**Example Questions:**")
        for i, question in enumerate(example_questions):
            if st.button(f"📝 Example {i+1}", key=f"sidebar_example_{i}", help=question, use_container_width=True):
                st.session_state.current_query = question
                st.rerun()
        
        st.divider()
        
        if st.session_state.chat_history:
            st.header("📈 Performance")
            last_result = st.session_state.chat_history[-1]
            st.metric("Last Query", f"{last_result['execution_time']:.1f}s")
            st.metric("Total Queries", len(st.session_state.chat_history))
            
            total_queries = len(st.session_state.chat_history)
            avg_time = sum(r['execution_time'] for r in st.session_state.chat_history) / total_queries
            async_queries = sum(1 for r in st.session_state.chat_history if r['async_mode'])
            
            st.metric("Average Time", f"{avg_time:.2f}s")
            st.metric("Async Ratio", f"{async_queries}/{total_queries}")
            
            if st.button("🗑️ Clear History", type="secondary", use_container_width=True):
                st.session_state.chat_history = []
                st.success("History cleared!")
                st.rerun()
        else:
            st.header("📈 Performance")
            st.write("No queries executed yet")
        
        st.divider()
        
        st.header("ℹ️ System Info")
        st.info("""
        **🤖 Powered by:**
        - CrewAI Framework
        - DuckDB SQL Engine  
        - Async Processing
        - Interactive Charts
        """)

def create_chat_tab():
    """Create the main chat interface tab."""
    
    user_query = st.text_area(
        "**What would you like to know about your ecommerce data?**",
        height=120,
        placeholder="e.g., What product category has the highest current sales performance?",
        value=st.session_state.get('current_query', ''),
        key="main_query_input"
    )
    
    col_btn1, col_btn2 = st.columns([4, 1])
    
    with col_btn1:
        analyze_button = st.button("🔍 **Analyze Data**", type="primary", use_container_width=True)
    
    with col_btn2:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.current_query = ""
            st.rerun()
    
    use_async = st.session_state.get('use_async_setting', True)
    if analyze_button and user_query.strip():
        run_analysis(user_query.strip(), use_async)
    
    if st.session_state.chat_history:
        st.divider()
        display_results()

def create_data_info_tab():
    """Create the data sources information tab."""
    st.header("📊 Available Data Sources")
    st.markdown("*Explore the datasets available for analysis*")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 Dataset Details")
        
        for table_name, info in DATA_SOURCES.items():
            with st.expander(f"📊 {table_name.replace('_', ' ').title()}", expanded=False):
                st.markdown(f"**Description:** {info['description']}")
                st.markdown(f"**Total Columns:** {len(info['columns'])}")
                
                st.markdown("**Available Columns:**")
                cols_per_row = 3
                columns = info['columns']
                for i in range(0, len(columns), cols_per_row):
                    row_cols = st.columns(cols_per_row)
                    for j, col_name in enumerate(columns[i:i+cols_per_row]):
                        with row_cols[j]:
                            st.code(col_name, language=None)
                
                st.markdown("**Example Queries:**")
                sample_queries = generate_sample_queries(table_name)
                for query in sample_queries:
                    if st.button(f"Try: {query[:50]}...", key=f"sample_{table_name}_{hash(query)}", help=query):
                        st.session_state.current_query = query
                        st.success(f"✅ Query set: '{query[:50]}...' - Switch to Analytics Chat tab to run it!")
    
    with col2:
        st.subheader("📈 Data Overview")
        
        total_tables = len(DATA_SOURCES)
        total_columns = sum(len(info['columns']) for info in DATA_SOURCES.values())
        
        st.metric("Total Datasets", total_tables)
        st.metric("Total Columns", total_columns)
        st.metric("Avg Columns/Dataset", f"{total_columns/total_tables:.1f}")
        
        st.subheader("📊 Dataset Categories")
        categories = {}
        for table_name in DATA_SOURCES.keys():
            if 'sales' in table_name.lower():
                categories['Sales & Performance'] = categories.get('Sales & Performance', 0) + 1
            elif 'customer' in table_name.lower() or 'engagement' in table_name.lower():
                categories['Customer Analytics'] = categories.get('Customer Analytics', 0) + 1
            elif 'forecast' in table_name.lower() or 'analog' in table_name.lower():
                categories['Forecasting & Trends'] = categories.get('Forecasting & Trends', 0) + 1
            else:
                categories['Other'] = categories.get('Other', 0) + 1
        
        for category, count in categories.items():
            st.write(f"• **{category}**: {count} datasets")



def generate_sample_queries(table_name: str) -> list:
    """Generate sample queries for a specific table."""
    base_queries = {
        "global_sales_performance_overview": [
            "What product category has the highest current sales performance?",
            "Compare historical peak performance across regions",
            "Show me sales performance trends by year"
        ],
        "customer_engagement_by_region": [
            "How does North America's customer engagement compare to other regions?",
            "Which regions have the most consistent engagement over time?",
            "Show customer engagement trends by product category"
        ],
        "daily_sales_performance_trends": [
            "How do promotional days impact daily sales performance?",
            "What are the daily sales trends for luxury goods?",
            "Compare current vs historical daily sales"
        ],
        "sales_forecast_analog_analysis": [
            "What year was most similar to current sales patterns?",
            "Which product categories have the best ROI on advertising?",
            "Show me market competitiveness analysis"
        ],
        "customer_churn_risk_comparison": [
            "What regions have the highest customer churn risk?",
            "Compare churn risk levels across different seasons",
            "Show upcoming year churn predictions"
        ]
    }
    
    return base_queries.get(table_name, [
        f"Analyze trends in {table_name.replace('_', ' ')}",
        f"Show top performers in {table_name.replace('_', ' ')}",
        f"Compare metrics across {table_name.replace('_', ' ')}"
    ])

def run_analysis(query: str, use_async: bool):
    """Run the analysis with clean progress indication."""
    with st.spinner("🤖 Analyzing your data..."):
        try:
            configure_streamlit_logging(level="INFO")
            
            inputs = {
                'user_query': query,
                'current_date': datetime.now().strftime('%Y-%m-%d')
            }
            
            crew = get_crew_instance(use_async)
            start_time = time.time()
            
            show_debug = st.session_state.get('show_debug', False)
            
            if use_async:
                try:
                    try:
                        loop = asyncio.get_running_loop()
                        if show_debug:
                            st.info("🔄 Running in Streamlit async mode (thread-based)")
                        import concurrent.futures
                        with concurrent.futures.ThreadPoolExecutor() as executor:
                            future = executor.submit(lambda: asyncio.run(crew.kickoff_async(inputs)))
                            result = future.result()
                    except RuntimeError:
                        if show_debug:
                            st.info("🚀 Running in pure async mode")
                        result = asyncio.run(crew.kickoff_async(inputs))
                except Exception as async_error:
                    st.warning(f"Async execution failed, using sync with async tools: {async_error}")
                    result = crew.kickoff_sync(inputs)
            else:
                if show_debug:
                    st.info("🐌 Running in sync mode")
                result = crew.kickoff_sync(inputs)
            
            end_time = time.time()
            
            response_text = str(result)
            
            cleaned_response = process_response_with_images(response_text)
            image_paths = st.session_state.get('current_images', {})
            
            result_data = {
                'timestamp': datetime.now(),
                'query': query,
                'response': cleaned_response,
                'original_response': response_text,
                'image_paths': image_paths,
                'execution_time': end_time - start_time,
                'async_mode': use_async
            }
            
            st.session_state.chat_history.append(result_data)
            st.session_state.current_query = ""
            
            st.success(f"✅ Analysis completed in {result_data['execution_time']:.2f}s")
            
            if show_debug:
                docker_benchmark = 25.0
                if result_data['execution_time'] <= docker_benchmark * 1.2:
                    st.success("🚀 Performance matches Docker async execution!")
                elif result_data['execution_time'] <= docker_benchmark * 2:
                    st.warning(f"⚠️ Slower than Docker ({docker_benchmark}s), but acceptable")
                else:
                    st.error(f"❌ Much slower than Docker benchmark ({docker_benchmark}s). Check async implementation.")
            
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Analysis failed: {str(e)}")

def display_results():
    """Display analysis results in a clean format with improved layout."""
    st.subheader("📋 Analysis Results")
    
    auto_expand_latest = st.session_state.get('auto_expand_latest', True)
    show_debug = st.session_state.get('show_debug', False)
    
    for i, result in enumerate(reversed(st.session_state.chat_history)):
        result_num = len(st.session_state.chat_history) - i
        
        query_preview = result['query'][:60] + "..." if len(result['query']) > 60 else result['query']
        execution_time = result['execution_time']
        mode_icon = "⚡" if result['async_mode'] else "🐌"
        
        with st.expander(
            f"**Q{result_num}:** {query_preview} | {execution_time:.1f}s {mode_icon}", 
            expanded=(i == 0 and auto_expand_latest)
        ):
            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
            with col1:
                st.caption(f"📝 **Query:** {result['query']}")
            with col2:
                st.caption(f"⏱️ **Time:** {result['execution_time']:.2f}s")
            with col3:
                st.caption(f"🕐 **At:** {result['timestamp'].strftime('%H:%M:%S')}")
            with col4:
                st.caption(f"{'⚡ Async' if result['async_mode'] else '🐌 Sync'}")
            
            st.divider()
            
            st.markdown("**📊 Analysis:**")
            display_response_with_inline_images(result['response'], result['image_paths'])
            
            if show_debug:
                with st.expander("🔍 Debug Information", expanded=False):
                    debug_col1, debug_col2 = st.columns(2)
                    
                    with debug_col1:
                        st.write(f"**Image paths found:** {len(result.get('image_paths', {}))}")
                        if result.get('image_paths'):
                            for original, normalized in result['image_paths'].items():
                                st.code(f'"{original}" -> "{normalized}"', language=None)
                    
                    with debug_col2:
                        st.write("**Original Response:**")
                        st.text_area(
                            "Raw response", 
                            result.get('original_response', 'Not available'),
                            height=200,
                            key=f"debug_text_{result_num}_{i}"
                        )



def main():
    """Main Streamlit application - Clean & Minimalist."""
    initialize_session_state()
    
    create_main_interface()

if __name__ == "__main__":
    main()