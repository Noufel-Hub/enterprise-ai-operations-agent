import asyncio
import sqlite3

import logging

from langchain_google_genai.chat_models import GoogleAPIError
from google.genai.errors import ServerError

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request

from src.models.equipment import Equipment
from src.models.measurement import Measurement
from src.database import get_connection

from langchain_core.messages import HumanMessage

from src.agent.mcp_graph import build_agent
from src.rag.vector_store import get_vector_store
from src.models.agent import AgentRequest, AgentResponse


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Initializing MCP-integrated agent...")

    app.state.agent = await build_agent()

    print("Initializing RAG knowledge base...")

    await asyncio.to_thread(get_vector_store)

    print("Enterprise AI Operations Agent is ready.")

    yield

    print("Shutting down Enterprise AI Operations Agent...")


app = FastAPI(
    title="Enterprise AI Operations Agent",
    version="0.2.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {"message": "Enterprise AI Operations Agent is running"}


@app.get("/equipment", response_model=list[Equipment])
def get_equipment():
    connection = get_connection()

    try:
        cursor = connection.execute("SELECT * FROM equipment")
        equipment = [dict(row) for row in cursor.fetchall()]
        return equipment

    finally:
        connection.close()


@app.post("/equipment", response_model=Equipment, status_code=201)
def create_equipment(equipment: Equipment):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO equipment (
                equipment_id,
                name,
                location,
                status
            )
            VALUES (?, ?, ?, ?)
        """, (
            equipment.equipment_id,
            equipment.name,
            equipment.location,
            equipment.status.value
        ))

        connection.commit()
        return equipment

    except sqlite3.IntegrityError:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Equipment ID already exists"
        )

    finally:
        connection.close()


@app.get("/measurements", response_model=list[Measurement])
def get_measurements():
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT equipment_id, timestamp, temperature, pressure
            FROM measurements
            ORDER BY timestamp
        """)

        measurements = [dict(row) for row in cursor.fetchall()]
        return measurements

    finally:
        connection.close()


@app.post("/measurements", response_model=Measurement, status_code=201)
def create_measurement(measurement: Measurement):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO measurements (
                equipment_id,
                timestamp,
                temperature,
                pressure
            )
            VALUES (?, ?, ?, ?)
        """, (
            measurement.equipment_id,
            measurement.timestamp.isoformat(),
            measurement.temperature,
            measurement.pressure
        ))

        connection.commit()
        return measurement

    except sqlite3.IntegrityError:
        connection.rollback()
        raise HTTPException(
            status_code=404,
            detail="Equipment not found"
        )

    finally:
        connection.close()


@app.post("/agent/ask", response_model=AgentResponse)
async def ask_agent(
    request: AgentRequest,
    http_request: Request
):

    agent = http_request.app.state.agent

    try:

        result = await agent.ainvoke({
            "messages": [
                HumanMessage(content=request.question)
            ]
        })

        final_message = result["messages"][-1]

        return AgentResponse(answer=final_message.text)

    except (GoogleAPIError, ServerError) as exc:

        logger.exception("LLM provider request failed")

        raise HTTPException(
            status_code=503,
            detail=(
                "The AI service is temporarily unavailable. "
                "Please try again later."
            )
        ) from exc