import asyncio
import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from contextlib import AsyncExitStack

from mcp_client import MCPClient
from core.claude import Claude

from core.cli_chat import CliChat
from core.cli import CliApp

load_dotenv()

# Anthropic Config
claude_model = os.getenv("CLAUDE_MODEL", "")
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY", "")

if not claude_model:
    sys.exit("Error: CLAUDE_MODEL cannot be empty. Update .env")
if not anthropic_api_key:
    sys.exit("Error: ANTHROPIC_API_KEY cannot be empty. Update .env")

ALLOWED_SCRIPT_EXTENSIONS = {".py"}
MAX_INPUT_LENGTH = 100_000


async def main():
    claude_service = Claude(model=claude_model)

    server_scripts = sys.argv[1:]
    clients = {}

    for script in server_scripts:
        script_path = Path(script).resolve()
        if script_path.suffix not in ALLOWED_SCRIPT_EXTENSIONS:
            sys.exit(f"Error: '{script}' is not an allowed script type. Only {ALLOWED_SCRIPT_EXTENSIONS} are permitted.")
        if not script_path.is_file():
            sys.exit(f"Error: Server script '{script}' does not exist.")

    command, args = (
        ("uv", ["run", "mcp_server.py"])
        if os.getenv("USE_UV", "0") == "1"
        else ("python", ["mcp_server.py"])
    )

    async with AsyncExitStack() as stack:
        doc_client = await stack.enter_async_context(
            MCPClient(command=command, args=args)
        )
        clients["doc_client"] = doc_client

        for i, server_script in enumerate(server_scripts):
            client_id = f"client_{i}_{server_script}"
            client = await stack.enter_async_context(
                MCPClient(command="uv", args=["run", server_script])
            )
            clients[client_id] = client

        chat = CliChat(
            doc_client=doc_client,
            clients=clients,
            claude_service=claude_service,
        )

        cli = CliApp(chat)
        await cli.initialize()
        await cli.run()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
