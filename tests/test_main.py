import sqlite3
from typing import cast

import pytest
from fastapi.testclient import TestClient

from unittest.mock import AsyncMock, Mock
from langchain_core.messages import AIMessage

import src.main as main
from src.database import get_connection, init_db

from src.tools.sensor_tools import (
    get_equipment_status,
    list_equipment_by_status,
    get_measurement_statistics
)
import src.tools.sensor_tools as sensor_tools


@pytest.fixture
def client(monkeypatch):

    fake_agent = Mock()

    fake_agent.ainvoke = AsyncMock(
        return_value={
            "messages": [
                AIMessage(
                    content="Mocked agent response."
                )
            ]
        }
    )

    monkeypatch.setattr(
        main,
        "build_agent",
        AsyncMock(return_value=fake_agent)
    )

    monkeypatch.setattr(
        main,
        "get_vector_store",
        Mock(return_value=None)
    )

    with TestClient(main.app) as test_client:

        yield test_client


@pytest.fixture(autouse=True)
def setup_test_database(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test_operations.db"

    # Create the test database
    init_db(test_db_path)

    connection = get_connection(test_db_path)

    try:
        connection.executemany("""
            INSERT INTO equipment
                (equipment_id, name, location, status)
            VALUES (?, ?, ?, ?)
        """, [
            ("GAS-101", "Gas Analyzer 1", "Process Line A", "online"),
            ("GAS-102", "Gas Analyzer 2", "Process Line B", "warning"),
            ("GAS-103", "Gas Analyzer 3", "Process Line C", "offline")
        ])

        connection.executemany("""
            INSERT INTO measurements
                (equipment_id, timestamp, temperature, pressure)
            VALUES (?, ?, ?, ?)
        """, [
            ("GAS-101", "2026-10-11T10:00:00Z", 25.1, 101.3),
            ("GAS-101", "2026-10-11T10:01:00Z", 25.3, 101.4),
            ("GAS-102", "2026-10-11T10:00:00Z", 32.5, 102.1)
        ])

        connection.commit()

    finally:
        connection.close()

    # Redirect FastAPI database connections to our test database
    monkeypatch.setattr(
        main,
        "get_connection",
        lambda: get_connection(test_db_path)
    )

    yield test_db_path

def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Enterprise AI Operations Agent is running"
    }

def test_get_equipment(client):
    response = client.get("/equipment")

    assert response.status_code == 200

    equipment_list = response.json()

    assert len(equipment_list) == 3
    assert equipment_list[0]["equipment_id"] == "GAS-101"
    assert equipment_list[1]["equipment_id"] == "GAS-102"
    assert equipment_list[2]["equipment_id"] == "GAS-103"

def test_create_equipment(client):
    new_equipment = {
        "equipment_id": "GAS-104",
        "name": "Gas Analyzer 4",
        "location": "Process Line D",
        "status": "online"
    }

    response = client.post("/equipment", json=new_equipment)

    assert response.status_code == 201
    assert response.json() == new_equipment

def test_create_duplicate_equipment(client):
    duplicate_equipment = {
        "equipment_id": "GAS-101",
        "name": "Duplicate Gas Analyzer",
        "location": "Process Line X",
        "status": "warning"
    }

    response = client.post("/equipment", json=duplicate_equipment)

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Equipment ID already exists"
    }

def test_create_equipment_invalid_status(client):
    invalid_equipment = {
        "equipment_id": "GAS-105",
        "name": "Gas Analyzer 5",
        "location": "Process Line E",
        "status": "broken"
    }

    response = client.post("/equipment", json=invalid_equipment)

    assert response.status_code == 422

def test_equipment_persistence(client):
    new_equipment = {
        "equipment_id": "GAS-105",
        "name": "Gas Analyzer 5",
        "location": "Process Line E",
        "status": "online"
    }

    response = client.post("/equipment", json=new_equipment)
    assert response.status_code == 201

    response = client.get("/equipment")
    equipment_ids = [
        equipment["equipment_id"]
        for equipment in response.json()
    ]

    assert "GAS-105" in equipment_ids


def test_get_measurements(client):
    response = client.get("/measurements")

    assert response.status_code == 200

    measurements = response.json()

    assert len(measurements) == 3

    assert any(
        measurement["equipment_id"] == "GAS-101"
        and measurement["temperature"] == 25.1
        for measurement in measurements
    )

def test_create_measurement(client):
    new_measurement = {
        "equipment_id": "GAS-103",
        "timestamp": "2026-10-11T10:02:00Z",
        "temperature": 28.7,
        "pressure": 101.8
    }

    response = client.post("/measurements", json=new_measurement)

    assert response.status_code == 201
    assert response.json() == new_measurement

def test_create_measurement_invalid_timestamp(client):
    invalid_measurement = {
        "equipment_id": "GAS-103",
        "timestamp": "not_a_date",
        "temperature": 28.7,
        "pressure": 101.8
    }

    response = client.post(
        "/measurements",
        json=invalid_measurement
    )

    assert response.status_code == 422
    assert len(client.get("/measurements").json()) == 3

def test_create_measurement_negative_pressure(client):
    invalid_measurement = {
        "equipment_id": "GAS-103",
        "timestamp": "2026-10-11T10:02:00Z",
        "temperature": 28.7,
        "pressure": -50.0
    }

    response = client.post(
        "/measurements",
        json=invalid_measurement
    )

    assert response.status_code == 422
    assert len(client.get("/measurements").json()) == 3

def test_create_measurement_without_timezone(client):
    invalid_measurement = {
        "equipment_id": "GAS-103",
        "timestamp": "2026-10-11T10:02:00",
        "temperature": 28.7,
        "pressure": 101.8
    }

    response = client.post(
        "/measurements",
        json=invalid_measurement
    )

    assert response.status_code == 422
    assert len(client.get("/measurements").json()) == 3

def test_create_measurement_timezone_normalization(client):
    new_measurement = {
        "equipment_id": "GAS-103",
        "timestamp": "2026-10-11T12:00:00+02:00",
        "temperature": 28.7,
        "pressure": 101.8
    }

    response = client.post(
        "/measurements",
        json=new_measurement
    )

    assert response.status_code == 201
    assert response.json()["timestamp"] == "2026-10-11T10:00:00Z"
    assert len(client.get("/measurements").json()) == 4

def test_create_measurement_unknown_equipment(client):
    invalid_measurement = {
        "equipment_id": "GAS-999",
        "timestamp": "2026-10-11T10:02:00Z",
        "temperature": 28.7,
        "pressure": 101.8
    }

    response = client.post(
        "/measurements",
        json=invalid_measurement
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Equipment not found"
    assert len(client.get("/measurements").json()) == 3


def test_ask_agent(client):

    expected_answer = (
        "The latest temperature of GAS-101 is 28.5 °C."
    )

    fake_agent = main.app.state.agent

    fake_agent.ainvoke.return_value = {
        "messages": [
            AIMessage(content=expected_answer)
        ]
    }

    question = (
        "What is the latest temperature of GAS-101?"
    )

    response = client.post(
        "/agent/ask",
        json={"question": question}
    )

    assert response.status_code == 200

    assert response.json() == {
        "answer": expected_answer
    }

    fake_agent.ainvoke.assert_awaited_once()

    call_arguments = fake_agent.ainvoke.call_args.args[0]

    assert call_arguments["messages"][0].content == question


def test_ask_agent_empty_question(client):
    response = client.post(
        "/agent/ask",
        json={"question": ""}
    )

    assert response.status_code == 422


def test_get_equipment_status_tool(setup_test_database, monkeypatch):
    test_db_path = setup_test_database

    monkeypatch.setattr(
        sensor_tools,
        "get_connection",
        lambda: get_connection(test_db_path)
    )

    result = get_equipment_status.invoke({
        "equipment_id": "GAS-102"
    })

    assert result == {
        "equipment_id": "GAS-102",
        "name": "Gas Analyzer 2",
        "location": "Process Line B",
        "status": "warning"
    }


def test_list_equipment_by_status_tool(setup_test_database, monkeypatch):
    test_db_path = setup_test_database

    monkeypatch.setattr(
        sensor_tools,
        "get_connection",
        lambda: get_connection(test_db_path)
    )

    result = list_equipment_by_status.invoke({
        "status": "offline"
    })

    assert result == [
        {
            "equipment_id": "GAS-103",
            "name": "Gas Analyzer 3",
            "location": "Process Line C",
            "status": "offline"
        }
    ]

    empty_result = list_equipment_by_status.invoke({
        "status": "maintenance"
    })

    assert empty_result == []


def test_get_measurement_statistics_tool(
    setup_test_database, monkeypatch
):
    test_db_path = setup_test_database

    monkeypatch.setattr(
        sensor_tools,
        "get_connection",
        lambda: get_connection(test_db_path)
    )

    result = get_measurement_statistics.invoke({
        "equipment_id": "GAS-101"
    })

    assert result["equipment_id"] == "GAS-101"
    assert result["measurement_count"] == 2

    assert result["avg_temperature"] == pytest.approx(25.2)
    assert result["min_temperature"] == pytest.approx(25.1)
    assert result["max_temperature"] == pytest.approx(25.3)

    assert result["avg_pressure"] == pytest.approx(101.35)
    assert result["min_pressure"] == pytest.approx(101.3)
    assert result["max_pressure"] == pytest.approx(101.4)

    assert result["temperature_unit"] == "°C"
    assert result["pressure_unit"] == "kPa"


def test_ask_agent_provider_unavailable(client):

    fake_agent = main.app.state.agent

    fake_agent.ainvoke.side_effect = main.GoogleAPIError(
        code=503,
        response_json={
            "error": {
                "code": 503,
                "message": "This model is currently experiencing high demand.",
                "status": "UNAVAILABLE"
            }
        }
    )

    response = client.post(
        "/agent/ask",
        json={
            "question": "What is the status of GAS-101?"
        }
    )

    assert response.status_code == 503

    assert response.json() == {
        "detail": (
            "The AI service is temporarily unavailable. "
            "Please try again later."
        )
    }


def test_agent_initialization(client):

    mocked_build_agent = cast(
        AsyncMock,
        main.build_agent
    )

    mocked_get_vector_store = cast(
        Mock,
        main.get_vector_store
    )

    mocked_build_agent.assert_awaited_once()

    mocked_get_vector_store.assert_called_once()

    assert main.app.state.agent is not None

    assert main.app.state.agent is (
        mocked_build_agent.return_value
    )