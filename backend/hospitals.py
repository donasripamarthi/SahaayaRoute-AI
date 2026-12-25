
import math
import requests

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/hospitals", tags=["Hospitals"])

OVERPASS_URLS = [
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass-api.de/api/interpreter"
]

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in kilometers."""
    earth_radius = 6371

    lat1, lon1, lat2, lon2 = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * earth_radius * math.asin(math.sqrt(a))


@router.get("/nearby")
def find_nearby_hospitals(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    radius: int = Query(default=5000, ge=500, le=20000)
):
    query = f"""
    [out:json][timeout:20];
    (
      node["amenity"~"^(hospital|clinic)$"]
        (around:{radius},{latitude},{longitude});
      way["amenity"~"^(hospital|clinic)$"]
        (around:{radius},{latitude},{longitude});
      relation["amenity"~"^(hospital|clinic)$"]
        (around:{radius},{latitude},{longitude});
    );
    out center tags;
    """

    elements = None
    errors = []

    for url in OVERPASS_URLS:
        try:
            response = requests.post(
                url,
                data={"data": query},
                headers={
                    "User-Agent": "SahaayaRouteAI/1.0 (hackathon prototype)"
                },
                timeout=35
            )

            response.raise_for_status()
            elements = response.json().get("elements", [])
            break

        except (requests.RequestException, ValueError) as error:
            errors.append(f"{url}: {error}")

    if elements is None:
        print("Overpass errors:", errors)
        raise HTTPException(
            status_code=503,
            detail="All hospital map services are temporarily unavailable."
        )

    hospitals = []

    for item in elements:
        tags = item.get("tags", {})

        if item["type"] == "node":
            lat = item.get("lat")
            lon = item.get("lon")
        else:
            center = item.get("center", {})
            lat = center.get("lat")
            lon = center.get("lon")

        if lat is None or lon is None:
            continue

        distance = calculate_distance(
            latitude, longitude, lat, lon
        )

        hospitals.append({
            "name": tags.get("name", "Unnamed medical facility"),
            "type": tags.get("amenity", "medical facility"),
            "latitude": lat,
            "longitude": lon,
            "distance_km": round(distance, 2),
            "phone": tags.get("phone"),
            "address": tags.get("addr:full")
        })

    hospitals.sort(key=lambda h: h["distance_km"])

    return {
        "total_found": len(hospitals),
        "search_radius_meters": radius,
        "hospitals": hospitals,
        "notice": "Verify hospital availability and emergency services before relying on these results."
    }
