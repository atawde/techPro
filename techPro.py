from agents import Agent, Runner
import time
import asyncio
import copy
from pydantic import BaseModel, validator
from rich import print
from rich.console import Console
from rich.prompt import Prompt

class reasoner(BaseModel):  #use such object to make LLM return structured output
    score: int 
    reason: str  # 'Your reasoning for this score'
    question: str # 'QUestion asked to the candidate'

console = Console()

skill_area = ''
instructions = "You are conducting an intervie checking candidates level of expertise in {skill_area} \
                start with easy questions and move to more difficult based on candidates performance \
                Do not repeat question already asked \
                Give feedback to candidate about the answer he gave \
                Return a score as +1.0 for completly correct answer, +0,5 for partially correct answer , 0.0 for no answer and \
                -1.0 for wrong answer"

skill_area = 'Python'
py_agent = Agent(
    name = "Python Interviewer",
    handoff_description = "Interviewer for {skill_area} skills",
    instructions = instructions, 
#    tools = [WebSearchTool(search_context_size='low')]  # specify tool to be used when running this agent
#   model = "gpt-4.1-mini"                               # specify model to be used if default value isto be overridden
#   model_settings = ModelSettings(tool_choice="required") # make use of tool compulsory
    output_type = reasoner,
)

skill_area = 'Javascript'
js_agent = Agent(
    name = "Javascript Interviewer",
    handoff_description = "Interviewer for {skill_area} skills",
    instructions = instructions, 
    output_type = reasoner,
)

skill_area = 'DSA (Data Structures and Algorithms)'
dsa_agent = Agent(
    name = "DSA Interviewer",
    handoff_description = "Interviewer for {skill_area} skills",
    instructions = instructions,
    output_type = reasoner,
)

skill_area = 'SD (SYstem Design)'
sd_agent = Agent(
    name = "SD Interviewer",
    handoff_description = "Interviewer for {skill_area} skills",
    instructions = instructions,
    output_type = reasoner,
)

ho_agent = Agent(
    name = "Hand off agent",
    instructions = "Start with asking user skill area he wants to give interview. \
                    Based on reply decide which agent to call \
                    Stay with the last selection unless user says 'menu' \
                    When user says 'menu' ask again to choose between Python and Javascript, DSA & System Design",
    handoffs = [py_agent, js_agent, dsa_agent, sd_agent],
)

analyzer = Agent(
    name = "Analyzer agent",
    instructions = "You will analyze the answers given by the candidate and present a short summary of the Q&A that happened \
                    Summary should include strengths & weknesses of the candidate and areas to improve",
)

current_agent = Agent(
    name = '',
    handoff_description = '',
    instructions = '',
)

async def main():

    start = time.time()
    current_agent_name = ''

    while current_agent_name == '':
    #    prompt = input("Which skill you want to start with - Python, Javascript, DSA or System Programming. To change any time, type Menu: ")
        prompt = Prompt.ask("Which skill you want to start with: ", choices=["Python", "Javascript", "DSA", "System Programming"], default="Python")
        if prompt.lower().find('python') > -1:
            current_agent = copy.deepcopy(py_agent)
            current_agent_name = 'python'
            skill_area = 'Python'
        elif prompt.lower().find('javascript') > -1:
            current_agent = copy.deepcopy(js_agent)
            current_agent_name = 'javascript'
            skill_area = 'Javascript'
        elif prompt.lower().find('dsa') > -1:
            current_agent = copy.deepcopy(dsa_agent)
            current_agent_name = 'dsa'
            skill_area = 'DSA (Data Structures and Algorithms)'
        elif prompt.lower().find('system') > -1:
            current_agent = copy.deepcopy(sd_agent)
            current_agent_name = 'sd'
            skill_area = 'System Design'
        else:
            current_agent_name = ''

    while ((time.time() - start) < (15*60) ):
        result = await Runner.run(current_agent, prompt)
        print("\n")
        print(f"[italic green]{result.final_output}[/italic green]")
        prompt = console.input("[i]Prompt to AI agent: [/i]")
        if prompt.find('menu') > -1:
            current_agent = copy.deepcopy(ho_agent)
        if prompt.find('quit') > -1:
            break

    current_agent = copy.deepcopy(ho_agent)
    prompt = 'Candidate wants to end the interview session, please proceed with analysis now.'
    result = await Runner.run(current_agent, prompt)
    console.rule("[bold blue]Analysis of the interview session[/bold blue]")
    print(f"[bold blue]{result.final_output}[/bold blue]")
    console.rule("[bold blue]Hope this session was usefull to you. Do visit again.[/bold blue]")

#
#        time.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())