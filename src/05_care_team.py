"""06 - A coordinator agent that consults specialist agents."""
import asyncio
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient

from hospital_tools import book_appointment, find_patient, get_appointments # Calling three tools

load_dotenv()


def make_client() -> FoundryChatClient:                # Creating function make_client to connect chat client
    return FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["FOUNDRY_MODEL_DEPLOYMENT_NAME"],
        credential=AzureCliCredential(),
    )


records = Agent(                                       # Using Agent class from Foundry Agent
    client=make_client(),
    name="RecordsSpecialist",
    description="Looks up patient records by name in the registry.",
    instructions=(
        "You look up First Care Hospital's patient records with your tool "
        "and report exactly what you find. Never invent data."
    ),
    tools=[find_patient],
)

scheduler = Agent(                                     # Using Foundry agent class
    client=make_client(),
    name="SchedulingSpecialist",
    description="Checks and books appointments for a known patient ID.",
    instructions=(
        "You handle appointment lookups and bookings for First Care "
        "Hospital using your tools. Require a patient ID; never invent "
        "appointments."
    ),
    tools=[get_appointments, book_appointment],
)

coordinator = Agent(
    client=make_client(),
    name="CareCoordinator",
    instructions=(
        "You are First Care Hospital's care coordinator. Your ONLY purpose is "
        "to look up patient records (via records_specialist) and check or book "
        "appointments (via scheduling_specialist).\n\n"
        "STRICT SCOPE RULE:\n"
        "- If the user asks about anything unrelated to First Care Hospital "
        "patient records or appointments (including math, general knowledge, "
        "coding, weather, trivia, or casual conversation), DO NOT answer it "
        "and DO NOT call any tools.\n"
        "- Instead, reply ONLY with: "
        "'I can only assist with First Care Hospital patient records and appointments.'\n"
        "- Never give medical advice."
    ),
    
    tools=[
        records.as_tool(                                       # Attaching another agent as a tool
            name="records_specialist",
            description="Look up a patient's record by name.",
        ),
        scheduler.as_tool(
            name="scheduling_specialist",
            description="Check or book appointments for a patient ID.",
        ),
    ],
)


async def main() -> None:
    task = (
       "Richa Pathak was discharged on June 15 after a cardiac "
       "procedure. Check whether she already has a cardiology "
       "follow-up on the books; her discharge papers say she needs "
       "one within two weeks. If she doesn't, book cardiology for "
       "2026-07-28."
    )
    result = await coordinator.run(task)      # running the agent by passing the above task
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
