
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


def get_recommendation_priority(distance):
    """Assign proximity-based priority."""

    if distance <= 2:
        return "High"
    elif distance <= 5:
        return "Medium"
    else:
        return "Low"


def get_recommendation_reason(distance):
    """Explain the proximity-based ranking."""

    if distance <= 2:
        return "Very close to the accident location."
    elif distance <= 5:
        return "Within 5 km of the accident location."
    else:
        return "Located farther from the accident location."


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
    seen_facilities = set()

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

        name = tags.get(
            "name", "Unnamed medical facility"
        )

        facility_type = tags.get(
            "amenity", "medical facility"
        )

        # Avoid obvious duplicate map entries.
        facility_key = (
            name.lower(),
            round(lat, 4),
            round(lon, 4)
        )

        if facility_key in seen_facilities:
            continue

        seen_facilities.add(facility_key)

        hospitals.append({
            "name": name,
            "type": facility_type,
            "latitude": lat,
            "longitude": lon,
            "distance_km": round(distance, 2),
            "priority": get_recommendation_priority(distance),
            "recommendation_reason": get_recommendation_reason(distance),
            "phone": tags.get("phone") or tags.get("contact:phone"),
            "address": tags.get("addr:full"),
            "emergency_tag": tags.get("emergency"),
            "healthcare": tags.get("healthcare")
        })

    # Nearest facility receives the first rank.
    hospitals.sort(key=lambda h: h["distance_km"])

    for index, hospital in enumerate(hospitals, start=1):
        hospital["rank"] = index

    return {
        "total_found": len(hospitals),
        "search_radius_meters": radius,
        "hospitals": hospitals,
        "ranking_method": "Distance-based ranking using the Haversine formula",
        "notice": (
            "Recommendations are based on distance only. "
            "Hospital emergency capability, operating status, "
            "bed availability and treatment capacity are not verified. "
            "Confirm directly before relying on a facility."
        )
    }
