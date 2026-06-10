# venture-sensei/mcp_server/elastic_mcp.py
# This IS your MCP server. The agent calls it as a subprocess via stdio.
# You do NOT run this directly — it's launched by the agent automatically.

import os, json, asyncio
from datetime import datetime, timezone
from dotenv import load_dotenv
from elasticsearch import Elasticsearch
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

load_dotenv()

es = Elasticsearch(
    os.environ["ELASTIC_CLOUD_URL"],
    api_key=os.environ["ELASTIC_API_KEY"]
)

app = Server("venture-sensei-elastic")

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="search_market_data",
            description=(
                "Search Elasticsearch for market size, CAGR, growth trends, risks, and "
                "major players for a given industry or business idea. Always call this "
                "early in the viability assessment."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Industry name or business idea description"
                    },
                    "top_k": {"type": "integer", "default": 3}
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="find_competitors",
            description=(
                "Find the most similar existing companies to the user's business idea "
                "using Elasticsearch full-text search. Returns name, description, "
                "business model, strengths, and weaknesses."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "idea_description": {
                        "type": "string",
                        "description": "The user's business idea in their own words"
                    },
                    "top_k": {"type": "integer", "default": 4}
                },
                "required": ["idea_description"]
            }
        ),
        Tool(
            name="save_session",
            description=(
                "Save or update the user's idea and generated plan to Elasticsearch "
                "so they can resume later. Call this after generating a plan or "
                "viability score."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string"},
                    "idea_title": {"type": "string"},
                    "idea_description": {"type": "string"},
                    "viability_score": {"type": "number"},
                    "plan": {"type": "object"}
                },
                "required": ["session_id", "idea_title", "idea_description"]
            }
        ),
        Tool(
            name="get_session",
            description="Retrieve a previously saved session by session_id.",
            inputSchema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string"}
                },
                "required": ["session_id"]
            }
        ),
        Tool(
            name="list_sessions",
            description="List all saved idea sessions for the current user.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    try:
        if name == "search_market_data":
            result = es.search(
                index="market-data",
                body={
                    "query": {
                        "multi_match": {
                            "query": arguments["query"],
                            "fields": ["industry^2", "keywords^2", "key_trends"],
                            "fuzziness": "AUTO"
                        }
                    },
                    "size": arguments.get("top_k", 3)
                }
            )
            hits = [h["_source"] for h in result["hits"]["hits"]]
            if not hits:
                return [TextContent(type="text", text="No market data found. Use general knowledge.")]
            return [TextContent(type="text", text=json.dumps(hits, indent=2))]

        elif name == "find_competitors":
            result = es.search(
                index="competitors",
                body={
                    "query": {
                        "multi_match": {
                            "query": arguments["idea_description"],
                            "fields": ["name", "keywords^2", "description^2", "industry"],
                            "fuzziness": "AUTO"
                        }
                    },
                    "size": arguments.get("top_k", 4)
                }
            )
            hits = [h["_source"] for h in result["hits"]["hits"]]
            if not hits:
                return [TextContent(type="text", text="No similar competitors found in database.")]
            return [TextContent(type="text", text=json.dumps(hits, indent=2))]

        elif name == "save_session":
            doc = {
                **arguments,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            if not es.exists(index="idea-sessions", id=arguments["session_id"]):
                doc["created_at"] = doc["updated_at"]
            es.index(
                index="idea-sessions",
                id=arguments["session_id"],
                body=doc
            )
            return [TextContent(type="text", text=f"Session '{arguments['session_id']}' saved successfully.")]

        elif name == "get_session":
            result = es.get(
                index="idea-sessions",
                id=arguments["session_id"],
                ignore=404
            )
            if result.get("found"):
                return [TextContent(type="text", text=json.dumps(result["_source"], indent=2))]
            return [TextContent(type="text", text="Session not found.")]

        elif name == "list_sessions":
            result = es.search(
                index="idea-sessions",
                body={
                    "query": {"match_all": {}},
                    "sort": [{"updated_at": {"order": "desc"}}],
                    "size": 20,
                    "_source": ["session_id", "idea_title", "viability_score", "updated_at"]
                }
            )
            hits = [h["_source"] for h in result["hits"]["hits"]]
            return [TextContent(type="text", text=json.dumps(hits, indent=2))]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    except Exception as e:
        return [TextContent(type="text", text=f"Tool error: {str(e)}")]

async def main():
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())