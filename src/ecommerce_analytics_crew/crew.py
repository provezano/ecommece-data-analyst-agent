import asyncio
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List, Optional, Dict, Any
from ecommerce_analytics_crew.tools.ecommerce_data_analysis import ListAvailableTablesTool, GetTableSchemaTool, FetchAndQueryDatasetTool
from ecommerce_analytics_crew.tools.data_visualization_tool import DataVisualizationTool
from ecommerce_analytics_crew.tools.async_ecommerce_data_analysis import AsyncListAvailableTablesTool, AsyncGetTableSchemaTool, AsyncFetchAndQueryDatasetTool
from ecommerce_analytics_crew.tools.async_data_visualization_tool import AsyncDataVisualizationTool


@CrewBase
class EcommerceCrew():
    """Ecommerce Data Analysis Crew for querying and analyzing ecommerce datasets.
    
    Supports both synchronous and asynchronous execution modes with optional async tools.
    """

    agents: List[BaseAgent]
    tasks: List[Task]
    
    def __init__(self, use_async_tools: bool = False):
        """
        Initialize the EcommerceCrew.
        
        Args:
            use_async_tools (bool): Whether to use async versions of tools for better performance.
                                   Recommended for large datasets or concurrent operations.
        """
        super().__init__()
        self._use_async_tools = use_async_tools

    @agent
    def data_analyst(self) -> Agent:
        """Data analyst agent equipped with ecommerce data analysis tools."""
        if self._use_async_tools:
            tools = [AsyncListAvailableTablesTool(), AsyncGetTableSchemaTool(), AsyncFetchAndQueryDatasetTool()]
        else:
            tools = [ListAvailableTablesTool(), GetTableSchemaTool(), FetchAndQueryDatasetTool()]
            
        return Agent(
            config=self.agents_config['data_analyst'],
            verbose=False,
            tools=tools
        )

    @agent
    def data_visualizer(self) -> Agent:
        """Data visualizer agent equipped with visualization tools."""
        if self._use_async_tools:
            tools = [AsyncListAvailableTablesTool(), AsyncGetTableSchemaTool(), AsyncFetchAndQueryDatasetTool(), AsyncDataVisualizationTool()]
        else:
            tools = [ListAvailableTablesTool(), GetTableSchemaTool(), FetchAndQueryDatasetTool(), DataVisualizationTool()]
            
        return Agent(
            config=self.agents_config['data_visualizer'],
            verbose=False,
            tools=tools
        )

    @agent
    def final_response_generator(self) -> Agent:
        """Final response generator agent for creating comprehensive reports."""
        return Agent(
            config=self.agents_config['final_response_generator'],
            verbose=False,
        )

    @task
    def data_analyst_task(self) -> Task:
        """Task for analyzing ecommerce data and answering user queries."""
        return Task(
            config=self.tasks_config['data_analyst_task'],
            verbose=False,
        )

    @task
    def data_visualizer_task(self) -> Task:
        """Task for creating visualizations from ecommerce data analysis."""
        return Task(
            config=self.tasks_config['data_visualizer_task'],
            verbose=False,
        )

    @task
    def final_response_task(self) -> Task:
        """Task for generating the final comprehensive report."""
        return Task(
            config=self.tasks_config['final_response_task'],
            verbose=False,
        )

    @crew
    def crew(self) -> Crew:
        """Creates the EcommerceCrew crew with sequential processing."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            cache=True,
            verbose=False,
        )
    
    async def kickoff_async(self, inputs: Dict[str, Any]) -> Any:
        """
        Kickoff the crew asynchronously for non-blocking execution.
        
        Args:
            inputs (Dict[str, Any]): Dictionary containing input data required for tasks.
            
        Returns:
            CrewOutput: The result of the crew execution.
            
        Example:
            >>> crew = EcommerceCrew(use_async_tools=True)
            >>> result = await crew.kickoff_async({"user_query": "What are top sales?", "current_date": "2024-01-01"})
        """
        crew_instance = self.crew()
        return await crew_instance.kickoff_async(inputs=inputs)
    
    def kickoff_sync(self, inputs: Dict[str, Any]) -> Any:
        """
        Kickoff the crew synchronously (traditional blocking execution).
        
        Args:
            inputs (Dict[str, Any]): Dictionary containing input data required for tasks.
            
        Returns:
            CrewOutput: The result of the crew execution.
        """
        crew_instance = self.crew()
        return crew_instance.kickoff(inputs=inputs)
    
    async def run_multiple_queries_async(self, queries: List[Dict[str, Any]]) -> List[Any]:
        """
        Run multiple queries concurrently using async execution.
        
        Args:
            queries (List[Dict[str, Any]]): List of input dictionaries for each query.
            
        Returns:
            List[Any]: List of results from all queries.
            
        Example:
            >>> crew = EcommerceCrew(use_async_tools=True)
            >>> queries = [
            ...     {"user_query": "Top sales performance?", "current_date": "2024-01-01"},
            ...     {"user_query": "Customer churn analysis?", "current_date": "2024-01-01"}
            ... ]
            >>> results = await crew.run_multiple_queries_async(queries)
        """
        tasks = [self.kickoff_async(query_inputs) for query_inputs in queries]
        return await asyncio.gather(*tasks)