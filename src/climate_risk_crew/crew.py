from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from climate_risk_crew.tools.climate_risk_data_analysis import ListAvailableTablesTool, GetTableSchemaTool, FetchAndQueryDatasetTool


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

    @task
    def data_analyst_task(self) -> Task:
        """Task for analyzing climate risk data and answering user queries."""
        return Task(
            config=self.tasks_config['data_analyst_task'],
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