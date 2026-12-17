from dotenv import load_dotenv

from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

from src.agent.prompts import SYSTEM_PROMPT
from src.mcp_client.client import load_mcp_tools
from src.tools.knowledge_tools import retrieve_technical_knowledge


load_dotenv()


async def build_agent():
    """Build an agent with MCP operational tools and local RAG."""

    # Discover operational tools through MCP
    mcp_tools = await load_mcp_tools()

    # Combine remote MCP tools with the local RAG tool
    tools = [
        *mcp_tools,
        retrieve_technical_knowledge
    ]

    # Initialize the LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        max_retries=3
    )

    llm_with_tools = llm.bind_tools(tools)

    # Define the asynchronous agent node
    async def call_model(state: MessagesState):

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            *state["messages"]
        ]

        response = await llm_with_tools.ainvoke(messages)

        return {
            "messages": [response]
        }

    # Build the LangGraph workflow
    builder = StateGraph(MessagesState)

    builder.add_node("agent", call_model)

    builder.add_node("tools", ToolNode(tools))

    builder.add_edge(START, "agent")

    builder.add_conditional_edges(
        "agent",
        tools_condition
    )

    builder.add_edge("tools", "agent")

    return builder.compile()