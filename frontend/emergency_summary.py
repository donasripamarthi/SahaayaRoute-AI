import pydeck as pdk
import streamlit as st
import requests
import pandas as pd
from urllib.parse import quote
def render_emergency_summary(API_BASE):

    st.title("Emergency Response Summary")
    st.write(
        "Coordinate a verified accident, nearby hospital "
        "and driving route in one place."
    )

    # -----------------------------------------
    # 1. FETCH VERIFIED ACCIDENTS
    # -----------------------------------------

    st.subheader("1. Select Verified Accident")

    try:
        response = requests.get(
            f"{API_BASE}/accidents/",
            timeout=15
        )
        response.raise_for_status()

        incidents = response.json().get("incidents", [])

        verified_incidents = [
            incident for incident in incidents
            if str(incident.get("status", "")).lower() == "verified"
        ]

    except requests.RequestException as error:
        st.error(f"Could not retrieve accidents: {error}")
        return

    if not verified_incidents:
        st.warning("No verified accidents are currently available.")
        return

    incident_options = {
        (
            f"{incident.get('incident_id')} | "
            f"{incident.get('severity', 'Unknown')} | "
            f"{incident.get('reported_at', 'Unknown')}"
        ): incident
        for incident in verified_incidents
    }

    selected_label = st.selectbox(
        "Choose a verified accident",
        list(incident_options.keys())
    )

    incident = incident_options[selected_label]
        # Track the currently selected accident
    current_incident_id = str(
        incident.get("incident_id")
    )

    previous_incident_id = st.session_state.get(
        "emergency_selected_incident_id"
    )

    if previous_incident_id != current_incident_id:

        st.session_state["emergency_hospitals"] = []
        st.session_state["emergency_route"] = None
        st.session_state["emergency_route_hospital"] = None
        st.session_state["emergency_selected_hospital_id"] = None

        st.session_state["emergency_selected_incident_id"] = (
            current_incident_id
        )
    latitude = incident.get("latitude")
    longitude = incident.get("longitude")

    if latitude is None or longitude is None:
        st.error("The selected accident has no valid coordinates.")
        return

    # -----------------------------------------
    # 2. DISPLAY ACCIDENT DETAILS
    # -----------------------------------------

    st.subheader("2. Accident Details")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Accident ID",
        str(incident.get("incident_id", "N/A"))
    )

    col2.metric(
        "Severity",
        str(incident.get("severity", "Unknown"))
    )

    col3.metric(
        "Verification",
        str(incident.get("status", "Unknown")).title()
    )

    st.write(f"**Reported by:** {incident.get('reporter_name', 'N/A')}")
    st.write(f"**Reported at:** {incident.get('reported_at', 'N/A')}")
    st.write(f"**Latitude:** {latitude}")
    st.write(f"**Longitude:** {longitude}")

 
    # -----------------------------------------
    # AI-ASSISTED SEVERITY ASSESSMENT
    # RETRIEVE FROM PERMANENT DATABASE
    # -----------------------------------------

    st.subheader("AI-Assisted Severity Assessment")

    severity_result = None

    try:
        severity_response = requests.get(
            f"{API_BASE}/severity/{current_incident_id}",
            timeout=15
        )

        severity_response.raise_for_status()

        saved_assessments = severity_response.json().get(
            "assessments", []
        )

        # API returns newest assessment first
        if saved_assessments:
            severity_result = saved_assessments[0]

    except requests.RequestException as error:
        st.error(
            f"Could not retrieve severity assessment: {error}"
        )

    if severity_result:

        if severity_result.get("urgent_indicators"):
            st.error(severity_result["assessment"])
        else:
            st.info(severity_result["assessment"])

        st.markdown("**Reported Emergency Indicators:**")

        urgent_indicators = severity_result.get(
            "urgent_indicators", []
        )

        if urgent_indicators:
            for indicator in urgent_indicators:
                st.write(f"- {indicator}")
        else:
            st.write("No listed urgent indicators were reported.")

        observations = severity_result.get("observations", [])

        st.markdown("**Additional Observations:**")

        if observations:
            for observation in observations:
                st.write(f"- {observation}")
        else:
            st.write("No additional observations recorded.")

        st.markdown("**Recommendation:**")
        st.info(severity_result.get("recommendation", "Not available"))

        st.caption(
            f"Assessment recorded: "
            f"{severity_result.get('assessed_at', 'Unknown')}"
        )

        st.caption(
            "Preliminary rule-based assessment. "
            "Operator review required; not a medical diagnosis."
        )

    else:
        st.warning(
            "No permanent severity assessment has been recorded "
            "for this accident."
        )

        st.info(
            "Open Accident Severity Assessment to assess this incident."
        )

    # -----------------------------------------
    # 3. FIND NEARBY HOSPITALS
    # -----------------------------------------

    st.subheader("3. Nearby Hospital Recommendation")

    if st.button("Find Nearby Hospitals"):

        try:
            hospital_response = requests.get(
                f"{API_BASE}/hospitals/nearby",
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "radius": 5000
                },
                timeout=30
            )

            hospital_response.raise_for_status()

            hospital_data = hospital_response.json()

            st.session_state["emergency_hospitals"] = (
                hospital_data.get("hospitals", [])
            )

        except requests.RequestException as error:
            st.error(f"Hospital search failed: {error}")
            return

    hospitals = st.session_state.get(
        "emergency_hospitals", []
    )

    if not hospitals:
        st.info("Click the button above to search for nearby hospitals.")
        return

    valid_hospitals = [
        hospital for hospital in hospitals
        if hospital.get("latitude") is not None
        and hospital.get("longitude") is not None
    ]

    if not valid_hospitals:
        st.warning("No hospitals with valid coordinates were found.")
        return

    hospital_options = {
        (
            f"{hospital.get('name', 'Unnamed facility')} "
            f"({hospital.get('distance_km', 'N/A')} km)"
        ): hospital
        for hospital in valid_hospitals
    }

    selected_hospital_label = st.selectbox(
        "Select a destination hospital",
        list(hospital_options.keys())
    )

    hospital = hospital_options[selected_hospital_label]
        # Track the selected hospital
    current_hospital_id = (
        f"{hospital.get('name')}|"
        f"{hospital.get('latitude')}|"
        f"{hospital.get('longitude')}"
    )

    previous_hospital_id = st.session_state.get(
        "emergency_selected_hospital_id"
    )

    if previous_hospital_id != current_hospital_id:

        st.session_state["emergency_route"] = None
        st.session_state["emergency_route_hospital"] = None

        st.session_state["emergency_selected_hospital_id"] = (
            current_hospital_id
        )
    st.write(f"**Hospital:** {hospital.get('name', 'N/A')}")
    st.write(f"**Distance from accident:** {hospital.get('distance_km', 'N/A')} km")
    st.write(f"**Phone:** {hospital.get('phone') or 'Not available'}")
    st.write(f"**Address:** {hospital.get('address') or 'Not available'}")

    # -----------------------------------------
    # 4. CALCULATE DRIVING ROUTE
    # -----------------------------------------

    st.subheader("4. Driving Route")

    if st.button("Calculate Emergency Route"):

        try:
            route_response = requests.get(
                f"{API_BASE}/routes/driving",
                params={
                    "origin_lat": latitude,
                    "origin_lon": longitude,
                    "destination_lat": hospital["latitude"],
                    "destination_lon": hospital["longitude"]
                },
                timeout=30
            )

            route_response.raise_for_status()

            st.session_state["emergency_route"] = (
                route_response.json()
            )

            st.session_state["emergency_route_hospital"] = (
                selected_hospital_label
            )

        except requests.RequestException as error:
            st.error(f"Route calculation failed: {error}")
            return

    
    route_data = st.session_state.get("emergency_route")

    # -----------------------------------------
    # EMERGENCY COORDINATION PROGRESS
    # -----------------------------------------

    st.divider()
    st.subheader("Emergency Coordination Progress")

    st.success("1. Accident verified")

    if hospitals:
        st.success("2. Nearby hospitals discovered")
    else:
        st.info("2. Waiting for hospital search")

    if hospital:
        st.success("3. Destination hospital selected")
    else:
        st.info("3. Waiting for hospital selection")

    if route_data:
        st.success("4. Driving route calculated")
    else:
        st.info("4. Waiting for route calculation")

    if not route_data:
        st.info(
            "Calculate the driving route to complete "
            "the coordination workflow."
        )
        return


    # -----------------------------------------
    # 5. FINAL EMERGENCY RESPONSE SUMMARY
    # -----------------------------------------

    route = route_data.get("recommended_route", {})

    st.divider()
    st.header("Emergency Response Summary")

    st.success("Accident, hospital and route information coordinated.")

    st.markdown("### Accident Information")

    st.write(f"**Incident ID:** {incident.get('incident_id', 'N/A')}")
    st.write(f"**Severity:** {incident.get('severity', 'Unknown')}")
    st.write("**Status:** Verified")

    st.markdown("### Hospital Information")

    st.write(f"**Destination:** {hospital.get('name', 'N/A')}")
    st.write(f"**Hospital distance:** {hospital.get('distance_km', 'N/A')} km")
    st.write(f"**Phone:** {hospital.get('phone') or 'Not available'}")

    st.markdown("### Route Information")

    col1, col2 = st.columns(2)

    col1.metric(
        "Road Distance",
        f"{route.get('distance_km', 'N/A')} km"
    )

    col2.metric(
        "Estimated Travel Time",
        f"{route.get('duration_minutes', 'N/A')} minutes"
    )

    instructions = route.get("instructions", [])

    st.markdown("### Driving Instructions")

    if instructions:
        for index, instruction in enumerate(instructions, start=1):
            if isinstance(instruction, dict):
                instruction_text = instruction.get(
                    "instruction",
                    str(instruction)
                )
            else:
                instruction_text = str(instruction)

            st.write(f"{index}. {instruction_text}")
    else:
        st.info("No turn-by-turn instructions available.")
    
    # -----------------------------------------
    # 6. DOWNLOAD EMERGENCY RESPONSE REPORT
    # -----------------------------------------

    st.markdown("### Download Emergency Report")
    
    severity_report = "No assessment recorded."

    if severity_result:

        urgent_indicators = severity_result.get(
            "urgent_indicators", []
        )

        observations = severity_result.get(
            "observations", []
        )

        severity_report = (
            f"Assessment: {severity_result.get('assessment', 'N/A')}\n"
            f"Urgent indicators: "
            f"{', '.join(urgent_indicators) or 'None reported'}\n"
            f"Additional observations: "
            f"{', '.join(observations) or 'None'}\n"
            f"Recommendation: "
            f"{severity_result.get('recommendation', 'N/A')}\n"
            f"Assessment timestamp: "
            f"{severity_result.get('assessed_at', 'Unknown')}\n"
            f"Operator review required: "
            f"{severity_result.get('requires_operator_review', True)}"
        )
    report = f"""
    PRELIMINARY SEVERITY ASSESSMENT
{severity_report}
SAHAAYAROUTE AI
EMERGENCY RESPONSE SUMMARY
================================

ACCIDENT INFORMATION
Incident ID: {incident.get('incident_id', 'N/A')}
Severity: {incident.get('severity', 'Unknown')}
Status: {incident.get('status', 'Unknown')}
Reported By: {incident.get('reporter_name', 'N/A')}
Reported At: {incident.get('reported_at', 'N/A')}

Accident Coordinates:
Latitude: {latitude}
Longitude: {longitude}

HOSPITAL INFORMATION
Hospital: {hospital.get('name', 'N/A')}
Distance: {hospital.get('distance_km', 'N/A')} km
Phone: {hospital.get('phone') or 'Not available'}
Address: {hospital.get('address') or 'Not available'}

DRIVING ROUTE
Road Distance: {route.get('distance_km', 'N/A')} km
Estimated Duration: {route.get('duration_minutes', 'N/A')} minutes

DRIVING INSTRUCTIONS
"""

    for index, instruction in enumerate(instructions, start=1):
        if isinstance(instruction, dict):
            instruction = instruction.get("instruction", str(instruction))

        report += f"{index}. {instruction}\n"

    report += """
================================
Generated by SahaayaRoute AI
Hackathon Prototype
Route estimates are not live traffic ETAs.
No emergency services are dispatched.
"""

    st.download_button(
        label="Download Emergency Report",
        data=report,
        file_name=f"emergency_report_{incident.get('incident_id', 'unknown')}.txt",
        mime="text/plain"
    )

    st.info(
        "Prototype notice: Route duration is an estimate from OSRM. "
        "Live traffic, road closures, emergency vehicle restrictions "
        "and hospital availability are not verified. "
        "This system does not dispatch emergency services."
    )

    
    # -----------------------------------------
    # 7. EMERGENCY ROUTE MAP
    # -----------------------------------------

    st.markdown("### Emergency Route Map")

    geometry = route.get("geometry", {})
    coordinates = geometry.get("coordinates", [])

    if coordinates:

        route_path = [
            [point[0], point[1]]
            for point in coordinates
        ]

        route_data = [{"path": route_path}]

        location_data = [
            {
                "name": "Accident Location",
                "longitude": float(longitude),
                "latitude": float(latitude),
                "color": [220, 40, 40]
            },
            {
                "name": "Selected Hospital",
                "longitude": float(hospital["longitude"]),
                "latitude": float(hospital["latitude"]),
                "color": [20, 150, 70]
            }
        ]

        # Driving route
        route_layer = pdk.Layer(
            "PathLayer",
            data=route_data,
            get_path="path",
            get_width=5,
            width_min_pixels=4,
            get_color=[0, 100, 255],
            pickable=True
        )

        # Smaller location markers
        location_layer = pdk.Layer(
            "ScatterplotLayer",
            data=location_data,
            get_position="[longitude, latitude]",
            get_radius=9,
            radius_units="pixels",
            radius_min_pixels=8,
            radius_max_pixels=12,
            get_fill_color="color",
            pickable=True
        )

        # Location labels
        text_layer = pdk.Layer(
            "TextLayer",
            data=location_data,
            get_position="[longitude, latitude]",
            get_text="name",
            get_size=13,
            get_color=[20, 20, 20],
            get_pixel_offset=[0, -18],
            billboard=True,
            pickable=True
        )

        midpoint_lat = (
            float(latitude) + float(hospital["latitude"])
        ) / 2

        midpoint_lon = (
            float(longitude) + float(hospital["longitude"])
        ) / 2

        view_state = pdk.ViewState(
            latitude=midpoint_lat,
            longitude=midpoint_lon,
            zoom=16,
            pitch=0
        )

        deck = pdk.Deck(
            layers=[
                route_layer,
                location_layer,
                text_layer
            ],
            initial_view_state=view_state,
            tooltip={"text": "{name}"},
            map_style="light"
        )

        st.pydeck_chart(deck)

        st.markdown(
            """
            **Map Legend**

            - 🔴 Red: Accident Location
            - 🟢 Green: Selected Hospital
            - 🔵 Blue: Driving Route
            """
        )

    else:
        st.warning(
            "Route geometry is unavailable. "
            "Please calculate the route again."
        )

    # -----------------------------------------
    # 8. EMERGENCY NOTIFICATION MODULE
    # -----------------------------------------

    st.divider()
    st.subheader("5. Emergency Notification")

    maps_url = (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={latitude},{longitude}"
        f"&destination={hospital['latitude']},{hospital['longitude']}"
        "&travelmode=driving"
    )

    notification_message = f"""
SAHAAYAROUTE AI - EMERGENCY ALERT
================================

A verified accident report requires attention.

ACCIDENT DETAILS
Incident ID: {incident.get('incident_id', 'N/A')}
Severity: {incident.get('severity', 'Unknown')}
Status: Verified

ACCIDENT LOCATION
Latitude: {latitude}
Longitude: {longitude}

RECOMMENDED HOSPITAL
Name: {hospital.get('name', 'N/A')}
Address: {hospital.get('address') or 'Not available'}
Phone: {hospital.get('phone') or 'Not available'}
Distance: {hospital.get('distance_km', 'N/A')} km

DRIVING ROUTE
Road Distance: {route.get('distance_km', 'N/A')} km
Estimated Duration: {route.get('duration_minutes', 'N/A')} minutes

MAP DIRECTIONS
{maps_url}

Please verify the information before taking action.

This is a hackathon prototype notification.
It does not confirm ambulance dispatch or hospital availability.
================================
"""

    st.text_area(
        "Notification Preview",
        value=notification_message,
        height=350,
        disabled=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="Download Notification",
            data=notification_message,
            file_name="emergency_notification.txt",
            mime="text/plain"
        )

    with col2:
        whatsapp_url = (
            "https://wa.me/?text="
            + quote(notification_message)
        )

        st.markdown(
            f"[Open WhatsApp to Share Notification]({whatsapp_url})"
        )
