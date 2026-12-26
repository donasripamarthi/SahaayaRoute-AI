
import requests

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(
    prefix="/routes",
    tags=["Route Optimization"]
)

OSRM_URL = "https://router.project-osrm.org/route/v1/driving"


@router.get("/driving")
def calculate_driving_route(
    origin_lat: float = Query(ge=-90, le=90),
    origin_lon: float = Query(ge=-180, le=180),
    destination_lat: float = Query(ge=-90, le=90),
    destination_lon: float = Query(ge=-180, le=180)
):
    """
    Calculate driving route between accident location
    and selected hospital.
    """

    # OSRM expects longitude,latitude order.
    coordinates = (
        f"{origin_lon},{origin_lat};"
        f"{destination_lon},{destination_lat}"
    )

    params = {
        "alternatives": "true",
        "steps": "true",
        "overview": "full",
        "geometries": "geojson"
    }

    try:
        response = requests.get(
            f"{OSRM_URL}/{coordinates}",
            params=params,
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

    except requests.RequestException as error:
        raise HTTPException(
            status_code=503,
            detail=f"Routing service unavailable: {error}"
        )

    if data.get("code") != "Ok":
        raise HTTPException(
            status_code=404,
            detail=data.get(
                "message",
                "No driving route found."
            )
        )

    routes = []

    for index, route in enumerate(data.get("routes", [])):

        instructions = []

        for leg in route.get("legs", []):
            for step in leg.get("steps", []):

                maneuver = step.get("maneuver", {})
                instruction = maneuver.get("type", "")

                modifier = maneuver.get("modifier", "")
                road_name = step.get("name", "")

                description = " ".join(
                    part for part in [
                        instruction,
                        modifier,
                        f"onto {road_name}" if road_name else ""
                    ] if part
                )

                if description:
                    instructions.append(description)

        routes.append({
            "route_number": index + 1,
            "distance_km": round(
                route["distance"] / 1000, 2
            ),
            "duration_minutes": round(
                route["duration"] / 60, 2
            ),
            "geometry": route.get("geometry"),
            "instructions": instructions
        })

    routes.sort(key=lambda item: item["duration_minutes"])

    return {
        "origin": {
            "latitude": origin_lat,
            "longitude": origin_lon
        },
        "destination": {
            "latitude": destination_lat,
            "longitude": destination_lon
        },
        "total_routes": len(routes),
        "recommended_route": routes[0],
        "alternative_routes": routes[1:],
        "notice": (
            "Estimated driving routes and durations from OSRM. "
            "Live traffic, road closures and emergency vehicle "
            "restrictions are not included. Verify the route "
            "before travel."
        )
    }
