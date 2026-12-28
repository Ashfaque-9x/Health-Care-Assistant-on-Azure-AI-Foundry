"""07 - An agent that uses the Microsoft Learn MCP server."""
import asyncio
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential
from agent_framework import Agent, MCPStreamableHTTPTool
from agent_framework.foundry import FoundryChatClient

load_dotenv()


async def main() -> None:
    # The MCP tool manages a live connection, so it is used as an
    # async context manager: connect, discover tools, disconnect.
    async with MCPStreamableHTTPTool(
        name="microsoft-learn",
        url="https://learn.microsoft.com/api/mcp",   # we are calling existing MCP server
    ) as learn_docs:                                 # attaching the above url as tool with name learn_docs
        agent = Agent(
            client=FoundryChatClient(
                project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
                model=os.environ["FOUNDRY_MODEL_DEPLOYMENT_NAME"],
                credential=AzureCliCredential(),
            ),
            name="ITHelpdeskAgent",                 # we are giving name to agent
            instructions=(
                "You help First Care Hospital's IT team with Azure and " 
                "Microsoft Foundry questions. Always search the "
                "Microsoft Learn documentation with your tools before "
                "answering, and name the page your answer came from."
            ),
            tools=[learn_docs],
        )
        result = await agent.run(
            "How can foundry help me solve issues related to First Care Hospital?"
            "If you dont know about what we do, you can give answer in a general way on how Foundry can help hospitals?"
        )
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
