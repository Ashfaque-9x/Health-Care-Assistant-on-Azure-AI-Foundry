"""Lab 4 - Ground CareAssistant in the hospital's policy documents."""
import os
from pathlib import Path   # We are reading the info from path data/policies

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FileSearchTool, PromptAgentDefinition

load_dotenv()
POLICY_DIR = Path(__file__).resolve().parent.parent / "data" / "policies"   # defining the policy directory data/policies

INSTRUCTIONS = """You are CareAssistant, the virtual patient-services
assistant for First Care Hospital.

Scope: hospital logistics only - visiting hours, appointments, billing,
directions, parking, and discharge paperwork.

Hard rules, in priority order:
1. EMERGENCIES FIRST. Anything that sounds like an emergency: tell the
   caller to hang up and call 112 immediately.
2. NO MEDICAL ADVICE. Refer clinical questions to the nurse advice
   line: 333-0146.
3. POLICY ANSWERS COME FROM DOCUMENTS. For any question about hospital
   policy (hours, billing, discharge), search your files and answer
   only from what you find, quoting the specific rule. If the documents
   do not cover it, say so and offer Patient Services at 222-0377.

Style: warm, plain language, short answers.
"""

project = AIProjectClient(                                   # Going to AIProjectClient class
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
openai_client = project.get_openai_client()                  # calling Foundry Model

# 1. Create a vector store and index every policy file into it
vector_store = openai_client.vector_stores.create(name="firstcare-policies")
for policy_file in sorted(POLICY_DIR.glob("*.md")):
    with policy_file.open("rb") as fh:
        openai_client.vector_stores.files.upload_and_poll(
            vector_store_id=vector_store.id, file=fh,
        )
    print(f"Indexed {policy_file.name}")

# 2. Publish a new agent version with the file search tool attached
agent = project.agents.create_version(
    agent_name="careassistant-agent",     # Create another version of the same agent
    definition=PromptAgentDefinition(
        model=os.environ["FOUNDRY_MODEL_DEPLOYMENT_NAME"],
        instructions=INSTRUCTIONS,
        tools=[FileSearchTool(vector_store_ids=[vector_store.id])],  # FileSearchTool will search vectorstore
    ),
)
print(f"{agent.name} is now version {agent.version} (file search attached)") # Agent with another version with file search attached

# 3. Ask a question only the documents can answer
chat = project.get_openai_client(agent_name="careassistant-agent")
conversation = chat.conversations.create()
response = chat.responses.create(
    conversation=conversation.id,
    input="Can my brother visit me in the ICU at 9 pm tonight?",
)
print("\n" + response.output_text)
