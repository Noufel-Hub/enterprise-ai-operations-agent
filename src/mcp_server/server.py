from mcp.server.fastmcp import FastMCP
from src.tools.sensor_tools import (
    get_equipment_status,
    get_latest_measurement,
    list_equipment_by_status,
    get_measurement_statistics,
)


mcp = FastMCP("Industrial Operations")


@mcp.tool()
def equipment_status(equipment_id: str) -> dict:
    """Retrieve the current status and details of equipment by its ID."""
    return get_equipment_status.invoke({
        "equipment_id": equipment_id
    })

@mcp.tool()
def latest_measurement(equipment_id: str) -> dict:
    """Retrieve the latest recorded temperature and pressure
    measurements for a specific equipment ID.
    """
    return get_latest_measurement.invoke({
        "equipment_id": equipment_id
    })


@mcp.tool()
def equipment_by_status(status: str) -> list[dict]:
    """Retrieve all equipment with a specified status:
    online, offline, or warning.
    """
    return list_equipment_by_status.invoke({
        "status": status
    })


@mcp.tool()
def measurement_statistics(equipment_id: str) -> dict:
    """Calculate average, minimum, and maximum temperature
    and pressure, and measurement count for a specific equipment ID.

    Statistics cover all available measurements.
    """
    return get_measurement_statistics.invoke({
        "equipment_id": equipment_id
    })


if __name__ == "__main__":
    mcp.run(transport="stdio")