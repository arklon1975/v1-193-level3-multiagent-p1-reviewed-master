import self
from langchain_openai import chatOpenAI
from log_manager import append_event
from agents import ResearchAgents
from tasks import ResearchTasks
from crewai import Crew

class TechnologyResearchCrew:
    def __init__(self, input_id, technologies: list[str], businessareas: list[str]):
        self.input_id = input_id
        self.crew = None
        self.technologies = technologies
        self.businessareas = businessareas
        self.agent = chatOpenAI(model="gpt-4", temperature=0.7)

    def start(self):
        print(f"Starting crew for {self.input_id} with technologies: {self.technologies} and business areas: {self.businessareas}")
        # Aquí iría la lógica para iniciar el proceso con los agentes
        # Por ejemplo, podrías usar self.agent para hacer preguntas o generar contenido relacionado con las tecnologías y áreas de negocio proporcionadas.

    def setup_crew(self, technologies: list[str], businessareas: list[str], companies=None, positions=None):
        self.technologies = technologies
        self.businessareas = businessareas
        print(f"Crew {self.input_id} updated with new technologies: {self.technologies} and business areas: {self.businessareas}")

        #  DONE: SETUP AGENTS
        agents = ResearchAgents()
        research_manager = agents.research_manager(companies, positions)
        research_agent = agents.research_agent()


        #  DONE: SETUP TASKS
        tasks = ResearchTasks(input_id=self.input_id)

        technology_research_tasks = [
                    tasks.technology_research(research_agent, technology, businessareas)
                    for technology in technologies
                ]

            manage_research_task = tasks.manage_research(
                 research_manager, technologies, businessareas, technology_research_tasks)





        #  DONE : CREATE CREW


           self.crew = Crew(
               agents=[research_manager, research_agent],
                tasks=[*technology_research_tasks, manage_research_task],
                verbose=2,
                            )




    def kickoff(self):
         if not self.crew:
             print(f"""Crew not found for 
             {self.input_id}""")
             return
         append_event(self.input_id, "CREW STARTED")
         try:
             print(f"""Running crew for 
             {self.input_id}""")
             results = self.crew.kickoff()
             append_event(self.input_id, "CREW STARTED")
             return results

         except Exception as e:
             append_event(self.input_id, "CREW STARTED")
             return str(e)