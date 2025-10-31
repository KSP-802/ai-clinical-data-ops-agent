import os
from pathlib import Path
from typing import Dict, Any, List

USE_LLM = str(os.getenv("USE_LLM", "false")).lower() in ("1","true","yes")

def assemble_crew():
    if USE_LLM:
        try:
            from crewai import Agent, Task, Crew
            from litellm import completion
        except Exception as e:
            print(f"[crew] LLM mode requested but not available: {e}. Falling back to simulation.")
            return None
        planner = Agent(role="Planner", goal="Select relevant SDTM checks.", backstory="CDISC-savvy planner.")
        executor = Agent(role="Executor", goal="Run validators and fix issues.", backstory="Python data engineer.")
        reporter = Agent(role="Reporter", goal="Summarize results.", backstory="QA specialist.")
        return Crew(agents=[planner, executor, reporter], tasks=[])
    else:
        return None
