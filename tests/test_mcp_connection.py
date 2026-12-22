
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    server_url = "http://127.0.0.1:8001/mcp"

    print("Connecting to Twiggy Genie MCP Server...")

    async with streamablehttp_client(server_url) as (
        read_stream,
        write_stream,
        get_session_id
    ):
        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()

            print("\nMCP connection successful!")

            result = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in result.tools:
                print(f"- {tool.name}: {tool.description}")

            print(f"\nTotal tools available: {len(result.tools)}")


if __name__ == "__main__":
    asyncio.run(main())
