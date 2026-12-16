from dotenv import load_dotenv

from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

from src.agent.prompts import SYSTEM_PROMPT

from src.tools.sensor_tools import (
    get_latest_measurement,
    get_equipment_status,
    list_equipment_by_status,
    get_measurement_statistics
)

from src.tools.knowledge_tools import (
    retrieve_technical_knowledge
)


load_dotenv()


tools = [
    get_latest_measurement,
    get_equipment_status,
    list_equipment_by_status,
    get_measurement_statistics,
    retrieve_technical_knowledge
]


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_retries=1
)


llm_with_tools = llm.bind_tools(tools)


def call_model(state: MessagesState):

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *state["messages"]
    ]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }


def build_agent():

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


agent = build_agent()