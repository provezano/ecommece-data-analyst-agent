from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from climate_risk_crew.tools.climate_risk_data_analysis import ListAvailableTablesTool, GetTableSchemaTool, FetchAndQueryDatasetTool
from climate_risk_crew.tools.data_visualization_tool import DataVisualizationTool


@CrewBase
class ClimateRiskCrew():
    """Climate Risk Analysis Crew for querying and analyzing climate risk datasets."""

    agents: List[BaseAgent]
    tasks: List[Task]

    @agent
    def data_analyst(self) -> Agent:
        """Data analyst agent equipped with climate risk analysis tools."""
        return Agent(
            config=self.agents_config['data_analyst'],
            verbose=False,
            tools=[ListAvailableTablesTool(), GetTableSchemaTool(), FetchAndQueryDatasetTool()]
        )

    @agent
    def data_visualizer(self) -> Agent:
        """Data visualizer agent equipped with visualization tools."""
        return Agent(
            config=self.agents_config['data_visualizer'],
            verbose=False,
            tools=[ListAvailableTablesTool(), GetTableSchemaTool(), FetchAndQueryDatasetTool(), DataVisualizationTool()]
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
        """Task for analyzing climate risk data and answering user queries."""
        return Task(
            config=self.tasks_config['data_analyst_task'],
            verbose=False,
        )

    @task
    def data_visualizer_task(self) -> Task:
        """Task for creating visualizations from climate risk data analysis."""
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
        """Creates the ClimateRiskCrew crew with sequential processing."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=False,
        )