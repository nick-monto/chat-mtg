from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from chat_mtg.tools.custom_tool import card_search_tool
from typing import List
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
from crewai.memory import ShortTermMemory
from crewai.memory.storage.rag_storage import RAGStorage
from crewai.knowledge.knowledge_config import KnowledgeConfig
from crewai.knowledge.storage.knowledge_storage import KnowledgeStorage
from pydantic import BaseModel

class Card(BaseModel):
    name: str
# Define the Pydantic model for the blog
class Cards(BaseModel):
    cards: List[Card]

# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators


embedder_config={
    "provider": "ollama",
    "config": {
        "model_name": "nomic-embed-text",
        "url": "http://localhost:11434/api/embeddings"
    }
} # type: ignore[index]
knowledge_config = KnowledgeConfig(results_limit=15, score_threshold=0.7)
# Define knowledge sources
rulebook_text = TextFileKnowledgeSource(
    file_paths=["rulebook.txt"],
)

@CrewBase
class ChatMtg():
    """ChatMtg crew"""

    agents: List[BaseAgent]
    tasks: List[Task]
    
    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @agent
    def card_extractor(self) -> Agent:
        return Agent(
            config=self.agents_config['card_extractor'],
            verbose=True
        )

    @agent
    def card_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['card_researcher'],
            tools=[card_search_tool], # type: ignore[index]
            verbose=True
        )

    @agent
    def judge(self) -> Agent:
        return Agent(
            config=self.agents_config['judge'], # type: ignore[index]
            knowledge_sources=[rulebook_text],
            knowledge_config=knowledge_config,
            embedder=embedder_config,
            verbose=True
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def card_extract_task(self) -> Task:
        return Task(
            config=self.tasks_config['card_extraction'],
            output_json=Cards, # type: ignore[index]
        )
    
    @task
    def card_research_task(self) -> Task:
        return Task(
            config=self.tasks_config['card_research']
        )
    
    @task
    def judge_task(self) -> Task:
        return Task(
            config=self.tasks_config['judge_task'],
            output_file='ruling.txt'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the ChatMtg crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            # embedder=embedder_config,
            # short_term_memory=ShortTermMemory(
            #     storage=RAGStorage(
            #         embedder_config=embedder_config,
            #         type="short_term",
            #         path="./db/memory.json"
            #     ),
            # ),
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )