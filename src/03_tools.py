"""03 - A tool-using scheduling assistant (Microsoft Agent Framework)."""
import asyncio
import os

# We are not creating the Foundry agent here. We are only calling the hospital_tools here

from dotenv import load_dotenv
from azure.identity import AzureCliCredential  # It will help in using Azure credentials to connect to Azure
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient  # FoundryChatClient Class which me connecting to Foundry Model

from hospital_tools import book_appointment, find_patient, get_appointments  # Importing three function from other file

load_dotenv()  # the Agent Framework does not load .env on its own


async def main() -> None:
    agent = Agent(
        client=FoundryChatClient(
            project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
            model=os.environ["FOUNDRY_MODEL_DEPLOYMENT_NAME"],
            credential=AzureCliCredential(),
        ),
        name="SchedulingAssistant",
        instructions=(
            "You are the scheduling assistant for First Care "
            "Hospital. Always use your tools to look up patients and "
            "appointments before answering; never invent records. "
            "Confirm the patient's identity (name -> patient ID) before "
            "booking anything. Never give medical advice."
        ),
        tools=[find_patient, get_appointments, book_appointment],
    )

    session = agent.create_session()  # keeps multi-turn context
    print("Scheduling assistant ready. Type 'quit' to exit.")
    while True:
        user_text = input("\nYou: ").strip()
        if user_text.lower() in ("quit", "exit"):
            break
        result = await agent.run(user_text, session=session)
        print(f"\nAssistant: {result}")


if __name__ == "__main__":
    asyncio.run(main())
