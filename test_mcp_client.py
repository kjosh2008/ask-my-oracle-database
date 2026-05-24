import asyncio
import os
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

async def test_mcp_server():
    print("🔌 Connecting to Oracle MCP Server...\n")

    server_params = StdioServerParameters(
        command="python3",
        args=["oracle_mcp_server.py"],
        env={
            "DB_USER": os.getenv("DB_USER"),
            "DB_PASSWORD": os.getenv("DB_PASSWORD"),
            "DB_DSN": os.getenv("DB_DSN")
        }
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            # Initialize
            await session.initialize()
            print("✅ Connected to MCP Server!\n")

            # List available tools
            tools = await session.list_tools()
            print(f"🔧 Available tools ({len(tools.tools)}):")
            for tool in tools.tools:
                print(f"   • {tool.name}: {tool.description}")

            print("\n" + "="*50)

            # Test 1: Get schema
            print("\n📋 Testing get_schema...")
            result = await session.call_tool("get_schema", {})
            print(result.content[0].text)

            # Test 2: Get employee count
            print("\n👥 Testing get_employee_count...")
            result = await session.call_tool("get_employee_count", {})
            print(result.content[0].text)

            # Test 3: Get highest paid
            print("\n💰 Testing get_highest_paid...")
            result = await session.call_tool("get_highest_paid", {"limit": 3})
            print(result.content[0].text)

            # Test 4: Get audit logs
            print("\n🔐 Testing get_audit_logs...")
            result = await session.call_tool("get_audit_logs", {"limit": 3})
            print(result.content[0].text)

            # Test 5: Run custom SQL
            print("\n📊 Testing run_sql_query...")
            result = await session.call_tool(
                "run_sql_query",
                {"sql": "SELECT FIRST_NAME, LAST_NAME, SALARY FROM EMPLOYEES"}
            )
            print(result.content[0].text)

            print("\n🎉 All MCP tools tested successfully!")

if __name__ == "__main__":
    asyncio.run(test_mcp_server())