
import asyncio
import json
from dotenv import load_dotenv
import os

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

load_dotenv()

MCP_URL = os.getenv(
    "MCP_URL",
    "http://127.0.0.1:8001/mcp"
)


async def main():
    print("=" * 60)
    print("TWIGGY GENIE - MCP TOOL SCHEMAS")
    print("=" * 60)

    async with streamablehttp_client(MCP_URL) as (
        read_stream,
        write_stream,
        get_session_id
    ):
        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            result = await session.list_tools()

            for tool in result.tools:
                print("\nTOOL:", tool.name)
                print("DESCRIPTION:", tool.description)
                print("INPUT SCHEMA:")

                print(
                    json.dumps(
                        tool.inputSchema,
                        indent=4
                    )
                )

                print("-" * 60)


if __name__ == "__main__":
    asyncio.run(main())
