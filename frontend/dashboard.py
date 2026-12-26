
import streamlit as st
import pandas as pd
import requests
import json
import pydeck as pdk

from frontend.emergency_summary import render_emergency_summary
from frontend.severity_assessment import render_severity_assessment


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="SahaayaRoute AI",
    layout="wide"
)

API_BASE = "http://127.0.0.1:8000/api"


# ==================================================
# 2. HEALTHCARE FRESH THEME
# ==================================================

st.markdown("""
<style>

/* GLOBAL APPLICATION */

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: #F0F7F2 !important;
    color: #243B32 !important;
}

/* REMOVE STREAMLIT'S EMPTY TOP HEADER / WHITE STRIP */
header[data-testid="stHeader"] {
    display: none !important;
    height: 0 !important;
}

[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer {
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
}

/* Keep the dashboard content close to the top edge */
.block-container {
    padding-top: 0.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

/* HEADINGS */

h1, h2, h3, h4, h5, h6 {
    color: #195B46 !important;
    font-weight: 750 !important;
}

p, label {
    color: #344C40;
}

[data-testid="stCaptionContainer"] {
    color: #678477 !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #E2F0E6 !important;
    border-right: 1px solid #C9DFD0;
}

section[data-testid="stSidebar"] > div {
    background: transparent !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p {
    color: #195B46 !important;
}

/* SIDEBAR RADIO */

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: #F8FCF9 !important;
    border: 1px solid #D7E8DC !important;
    border-radius: 10px;
    padding: 10px 12px;
    margin-bottom: 7px;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #D5EBDD !important;
    border-color: #80B99A !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #195B46 !important;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E9DE !important;
    padding: 18px 20px;
    border-radius: 15px;
    box-shadow: 0 3px 12px rgba(25, 91, 70, 0.07);
}

[data-testid="stMetricLabel"] {
    color: #678477 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #195B46 !important;
    font-size: 29px !important;
    font-weight: 800 !important;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] button {
    background: #267B55 !important;
    color: #FFFFFF !important;
    border: 1px solid #267B55 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    padding: 9px 18px;
    transition: all 0.2s ease;
}

.stButton > button *,
.stDownloadButton > button *,
[data-testid="stFormSubmitButton"] button * {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] button:hover {
    background: #195B46 !important;
    color: #FFFFFF !important;
    border-color: #195B46 !important;
}

.stButton > button:focus,
.stDownloadButton > button:focus,
[data-testid="stFormSubmitButton"] button:focus {
    box-shadow: 0 0 0 3px rgba(38, 123, 85, 0.2) !important;
}

/* INPUTS */

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input {
    background: #FFFFFF !important;
    color: #243B32 !important;
    border: 1px solid #A9CDB5 !important;
    border-radius: 9px !important;
    caret-color: #195B46 !important;
}

[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #789184 !important;
    opacity: 1 !important;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border: 2px solid #39845F !important;
    box-shadow: 0 0 0 2px rgba(57, 132, 95, 0.12) !important;
}

/* SELECTBOX AND MULTISELECT */

[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border-color: #A9CDB5 !important;
    border-radius: 8px !important;
}

[data-baseweb="select"] * {
    color: #243B32 !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"] {
    background: #FFFFFF !important;
}

[data-baseweb="menu"] [role="option"] {
    color: #243B32 !important;
}

[data-baseweb="menu"] [role="option"]:hover {
    background: #E2F0E6 !important;
}

/* FORMS */

[data-testid="stForm"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E9DE !important;
    border-radius: 14px;
    padding: 20px;
}

/* DATA TABLES */

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E9DE !important;
    border-radius: 12px;
    overflow: hidden;
}

/* EXPANDERS */

[data-testid="stExpander"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E9DE !important;
    border-radius: 12px;
}

[data-testid="stExpander"] summary {
    color: #195B46 !important;
    font-weight: 650;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 10px;
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #C9DFD0;
}

.stTabs [data-baseweb="tab"] {
    color: #426653 !important;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #195B46 !important;
    border-bottom-color: #267B55 !important;
}

/* PROGRESS */

.stProgress > div > div > div > div {
    background: #267B55 !important;
}

/* LINKS */

a {
    color: #267B55 !important;
    font-weight: 600;
}

/* DIVIDERS */

hr {
    border-color: #D1E3D7 !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: #FFFFFF !important;
    border: 1px dashed #9ABDA5 !important;
    border-radius: 12px;
    padding: 12px;
}

/* RESPONSIVE */

@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    [data-testid="stMetric"] {
        padding: 12px;
    }

    [data-testid="stMetricValue"] {
        font-size: 23px !important;
    }
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# 3. COMMAND CENTER HEADER
# ==================================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:
    with st.container(border=True):
        st.caption("E M E R G E N C Y   O P E R A T I O N S   C E N T E R")
        st.title("SAHAAYAROUTE AI")
        st.markdown(
            "Intelligent Accident Detection & Emergency Response Coordination"
        )

with header_col2:
    with st.container(border=True):
        st.markdown("###  SYSTEM")
        st.success("ONLINE")
        st.caption("Backend connection is checked when API requests are made.")


# ==================================================
# 4. API HELPER FUNCTIONS
# ==================================================

def get_accidents():

    try:
        response = requests.get(
            f"{API_BASE}/accidents/",
            timeout=10
        )

        response.raise_for_status()

        return response.json().get("incidents", [])

    except requests.RequestException as error:

        st.error(f"Cannot connect to backend: {error}")

        return None


def get_hospitals(latitude, longitude, radius=5000):

    try:
        response = requests.get(
            f"{API_BASE}/hospitals/nearby",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "radius": radius
            },
            timeout=45
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        st.error(f"Hospital search failed: {error}")

        return None


def get_driving_route(
    origin_lat,
    origin_lon,
    destination_lat,
    destination_lon
):

    try:
        response = requests.get(
            f"{API_BASE}/routes/driving",
            params={
                "origin_lat": origin_lat,
                "origin_lon": origin_lon,
                "destination_lat": destination_lat,
                "destination_lon": destination_lon
            },
            timeout=40
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        st.error(f"Driving route calculation failed: {error}")

        return None


# ==================================================
# 5. ACCIDENT MAP FUNCTIONS
# ==================================================

def get_marker_color(severity):

    colors = {
        "high": [255, 50, 50],
        "medium": [255, 165, 0],
        "low": [0, 180, 100],
        "unknown": [150, 150, 150]
    }

    return colors.get(
        str(severity).lower(),
        [150, 150, 150]
    )


def display_accident_map(data):

    st.subheader("Interactive Accident Location Map")

    if data.empty:
        st.info("No accident locations available.")
        return

    map_df = data.copy()

    map_df["latitude"] = pd.to_numeric(
        map_df["latitude"],
        errors="coerce"
    )

    map_df["longitude"] = pd.to_numeric(
        map_df["longitude"],
        errors="coerce"
    )

    map_df = map_df.dropna(
        subset=["latitude", "longitude"]
    )

    map_df = map_df[
        map_df["latitude"].between(-90, 90)
        & map_df["longitude"].between(-180, 180)
    ]

    if map_df.empty:
        st.info("No valid accident coordinates found.")
        return

    map_df["color"] = map_df["severity"].apply(
        get_marker_color
    )

    view_state = pdk.ViewState(
        latitude=map_df["latitude"].mean(),
        longitude=map_df["longitude"].mean(),
        zoom=11,
        pitch=0
    )

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=map_df,
        get_position="[longitude, latitude]",
        get_fill_color="color",
        get_radius=150,
        pickable=True,
        auto_highlight=True
    )

    tooltip = {
        "html": """
        <b>Incident ID:</b> {incident_id}<br/>
        <b>Reporter:</b> {reporter_name}<br/>
        <b>Severity:</b> {severity}<br/>
        <b>Status:</b> {status}
        """,
        "style": {
            "backgroundColor": "#195B46",
            "color": "white"
        }
    }

    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        tooltip=tooltip
    )

    st.pydeck_chart(
        deck,
        use_container_width=True
    )

    st.caption(
        "Red: High | Orange: Medium | "
        "Green: Low | Grey: Unknown"
    )


# ==================================================
# 6. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.markdown("## SAHAAYAROUTE AI")
st.sidebar.caption("COMMAND CENTER")
st.sidebar.divider()

st.sidebar.subheader("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    [
        "Dashboard",
        "Report Accident",
        "Nearby Hospitals",
        "AI Video Analysis",
        "Emergency Response Summary",
        "Accident Severity Assessment",
    ],
)


# ==================================================
# 7. DASHBOARD
# ==================================================

if page == "Dashboard":

    st.header("Incident Overview")

    incidents = get_accidents()

    if incidents is not None:

        total = len(incidents)

        pending = sum(
            1 for item in incidents
            if item.get("status") == "pending_verification"
        )

        verified = sum(
            1 for item in incidents
            if item.get("status") == "verified"
        )

        rejected = sum(
            1 for item in incidents
            if item.get("status") == "rejected"
        )

        st.markdown("### Emergency Incident Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="TOTAL INCIDENTS",
                value=total,
                help="Total accident reports received"
            )

        with col2:
            st.metric(
                label="PENDING REVIEW",
                value=pending,
                help="Reports awaiting operator verification"
            )

        with col3:
            st.metric(
                label="VERIFIED INCIDENTS",
                value=verified,
                help="Reports verified by an operator"
            )

        with col4:
            st.metric(
                label="REJECTED REPORTS",
                value=rejected,
                help="Reports rejected after review"
            )

        st.divider()

        if incidents:

            df = pd.DataFrame(incidents)

            st.subheader("Search and Filter Accident Reports")

            search_text = st.text_input(
                "Search by Reporter Name or Incident ID"
            )

            severity_options = ["All"] + sorted(
                df["severity"].dropna().unique().tolist()
            )

            selected_severity = st.selectbox(
                "Filter by Severity",
                severity_options
            )

            status_options = ["All"] + sorted(
                df["status"].dropna().unique().tolist()
            )

            selected_status = st.selectbox(
                "Filter by Status",
                status_options
            )

            filtered_df = df.copy()

            if search_text.strip():

                search_mask = (
                    filtered_df["reporter_name"].astype(str).str.contains(
                        search_text.strip(),
                        case=False,
                        na=False
                    )
                    |
                    filtered_df["incident_id"].astype(str).str.contains(
                        search_text.strip(),
                        case=False,
                        na=False
                    )
                )

                filtered_df = filtered_df[search_mask]

            if selected_severity != "All":

                filtered_df = filtered_df[
                    filtered_df["severity"] == selected_severity
                ]

            if selected_status != "All":

                filtered_df = filtered_df[
                    filtered_df["status"] == selected_status
                ]

            st.write(
                f"Matching incidents: {len(filtered_df)}"
            )

            display_columns = [
                "incident_id",
                "reporter_name",
                "latitude",
                "longitude",
                "severity",
                "status",
                "reported_at"
            ]

            available_columns = [
                column for column in display_columns
                if column in filtered_df.columns
            ]

            st.dataframe(
                filtered_df[available_columns],
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            # OPERATOR VERIFICATION

            st.subheader("Operator Incident Verification")

            incident_options = {
                item["incident_id"]: (
                    f'{item.get("reporter_name", "Unknown")} | '
                    f'{item.get("severity", "Unknown")} | '
                    f'{item.get("status", "Unknown")}'
                )
                for item in incidents
                if item.get("status") == "pending_verification"
            }

            if incident_options:

                selected_id = st.selectbox(
                    "Select a pending incident",
                    options=list(incident_options.keys()),
                    format_func=lambda x: incident_options[x]
                )

                with st.form("verification_form"):

                    decision = st.selectbox(
                        "Operator Decision",
                        ["verified", "rejected"]
                    )

                    confirm = st.form_submit_button(
                        "Update Incident Status"
                    )

                    if confirm:

                        try:
                            response = requests.patch(
                                f"{API_BASE}/accidents/{selected_id}/status",
                                json={"status": decision},
                                timeout=10
                            )

                            response.raise_for_status()

                            st.success(
                                f"Incident marked as {decision}."
                            )

                            st.rerun()

                        except requests.RequestException as error:

                            st.error(
                                f"Status update failed: {error}"
                            )

            else:

                st.info(
                    "No pending incidents available for review."
                )

            st.divider()

            display_accident_map(filtered_df)

        else:

            st.info("No accident reports available yet.")


# ==================================================
# 8. REPORT ACCIDENT
# ==================================================

elif page == "Report Accident":

    st.header("Submit an Accident Report")

    st.warning(
        "Prototype only: Reports are stored for review. "
        "Submitting a report does not contact emergency services."
    )

    with st.form("accident_form"):

        reporter_name = st.text_input("Reporter Name")

        phone = st.text_input("Contact Number")

        latitude = st.number_input(
            "Latitude",
            value=16.7100,
            format="%.6f"
        )

        longitude = st.number_input(
            "Longitude",
            value=81.0950,
            format="%.6f"
        )

        severity = st.selectbox(
            "Estimated Severity",
            ["unknown", "low", "medium", "high"]
        )

        description = st.text_area(
            "Accident Description"
        )

        submitted = st.form_submit_button(
            "Submit Accident Report"
        )

        if submitted:

            if not reporter_name.strip():

                st.error("Please enter the reporter name.")

            elif len(phone.strip()) < 10:

                st.error("Please enter a valid contact number.")

            elif not description.strip():

                st.error("Please enter the accident description.")

            else:

                payload = {
                    "reporter_name": reporter_name.strip(),
                    "phone": phone.strip(),
                    "latitude": latitude,
                    "longitude": longitude,
                    "severity": severity,
                    "description": description.strip()
                }

                try:

                    response = requests.post(
                        f"{API_BASE}/accidents/report",
                        json=payload,
                        timeout=10
                    )

                    response.raise_for_status()

                    st.success(
                        "Accident report submitted successfully!"
                    )

                    st.json(response.json())

                except requests.RequestException as error:

                    st.error(
                        f"Submission failed: {error}"
                    )


# ==================================================
# 9. NEARBY HOSPITALS AND DRIVING ROUTES
# ==================================================

elif page == "Nearby Hospitals":

    st.header("Hospital Recommendation and Route Planning")

    st.warning(
        "Recommendations are based on mapped facilities and "
        "distance. Hospital availability and emergency services "
        "are not verified."
    )

    incidents = get_accidents()

    verified_incidents = [
        item for item in (incidents or [])
        if item.get("status") == "verified"
    ]

    search = False

    latitude = None
    longitude = None
    radius = 5000

    if verified_incidents:

        verified_lookup = {
            str(item["incident_id"]): item
            for item in verified_incidents
        }

        with st.form("automatic_hospital_form"):

            st.subheader("Select Verified Accident")

            selected_id = st.selectbox(
                "Choose an accident report",
                options=list(verified_lookup.keys()),
                format_func=lambda incident_id: (
                    f'{incident_id} | '
                    f'{verified_lookup[incident_id].get("reporter_name", "Unknown")} | '
                    f'{verified_lookup[incident_id].get("severity", "Unknown")}'
                )
            )

            radius = st.selectbox(
                "Hospital Search Radius",
                [2000, 5000, 10000, 15000, 20000],
                index=1,
                format_func=lambda x: f"{x / 1000:g} km"
            )

            search = st.form_submit_button(
                "Find Hospitals for This Accident"
            )

        selected_incident = verified_lookup[selected_id]

        latitude = float(selected_incident["latitude"])
        longitude = float(selected_incident["longitude"])

        st.info(
            f"Selected Accident: {selected_id}\n\n"
            f"Latitude: {latitude}\n\n"
            f"Longitude: {longitude}"
        )

    else:

        st.info(
            "No verified accident reports found. "
            "You can search using manual coordinates."
        )

        with st.form("manual_hospital_form"):

            latitude = st.number_input(
                "Accident Latitude",
                value=16.7100,
                format="%.6f"
            )

            longitude = st.number_input(
                "Accident Longitude",
                value=81.0950,
                format="%.6f"
            )

            radius = st.selectbox(
                "Hospital Search Radius",
                [2000, 5000, 10000, 15000, 20000],
                index=1,
                format_func=lambda x: f"{x / 1000:g} km"
            )

            search = st.form_submit_button(
                "Find Nearby Hospitals"
            )

    # SEARCH AND SAVE RESULTS

    if search:

        with st.spinner(
            "Finding nearby medical facilities..."
        ):

            result = get_hospitals(
                latitude,
                longitude,
                radius
            )

        if result is not None:

            st.session_state["hospital_search_result"] = result

            st.session_state["hospital_search_origin"] = (
                latitude,
                longitude
            )

            st.session_state.pop("route_result", None)
            st.session_state.pop("route_destination", None)

    # DISPLAY SAVED RESULTS

    result = st.session_state.get(
        "hospital_search_result"
    )

    if result is not None:

        origin = st.session_state.get(
            "hospital_search_origin"
        )

        if origin is not None:

            latitude, longitude = origin

            hospitals = result.get("hospitals", [])

            if hospitals:

                for index, hospital in enumerate(hospitals, start=1):

                    hospital.setdefault("rank", index)
                    hospital.setdefault("priority", "Unknown")
                    hospital.setdefault(
                        "recommendation_reason",
                        "Ranked using mapped distance."
                    )

                hospital_df = pd.DataFrame(hospitals)

                st.success(
                    f"Found {len(hospitals)} mapped medical facilities."
                )

                # PRIORITY METRICS

                high_priority = sum(
                    1 for h in hospitals
                    if h.get("priority") == "High"
                )

                medium_priority = sum(
                    1 for h in hospitals
                    if h.get("priority") == "Medium"
                )

                low_priority = sum(
                    1 for h in hospitals
                    if h.get("priority") == "Low"
                )

                col1, col2, col3, col4 = st.columns(4)

                col1.metric("Total Facilities", len(hospitals))
                col2.metric("High Priority", high_priority)
                col3.metric("Medium Priority", medium_priority)
                col4.metric("Low Priority", low_priority)

                st.divider()

                # RANKED HOSPITAL TABLE

                st.subheader("Ranked Hospital Recommendations")

                display_columns = [
                    "rank",
                    "name",
                    "type",
                    "distance_km",
                    "priority",
                    "recommendation_reason",
                    "phone",
                    "address"
                ]

                available_columns = [
                    column for column in display_columns
                    if column in hospital_df.columns
                ]

                st.dataframe(
                    hospital_df[available_columns],
                    use_container_width=True,
                    hide_index=True
                )

                # NEAREST FACILITY

                nearest = hospitals[0]

                st.subheader("Nearest Medical Facility")

                st.markdown(
                    f'**{nearest.get("name", "Unknown facility")}**'
                )

                st.write(
                    f'Distance: {nearest.get("distance_km", "N/A")} km'
                )

                st.write(
                    f'Priority: {nearest.get("priority", "Unknown")}'
                )

                st.write(
                    nearest.get(
                        "recommendation_reason",
                        "Ranked by distance."
                    )
                )

                if nearest.get("phone"):
                    st.write(f'Phone: {nearest["phone"]}')

                if nearest.get("address"):
                    st.write(f'Address: {nearest["address"]}')

                st.divider()

                # HOSPITAL MAP

                st.subheader("Interactive Hospital Location Map")

                hospital_map = hospital_df.copy()

                hospital_map["latitude"] = pd.to_numeric(
                    hospital_map["latitude"],
                    errors="coerce"
                )

                hospital_map["longitude"] = pd.to_numeric(
                    hospital_map["longitude"],
                    errors="coerce"
                )

                hospital_map = hospital_map.dropna(
                    subset=["latitude", "longitude"]
                )

                hospital_map = hospital_map[
                    hospital_map["latitude"].between(-90, 90)
                    & hospital_map["longitude"].between(-180, 180)
                ]

                priority_colors = {
                    "High": [0, 180, 80],
                    "Medium": [255, 165, 0],
                    "Low": [220, 60, 60],
                    "Unknown": [150, 150, 150]
                }

                if not hospital_map.empty:

                    hospital_map["color"] = hospital_map[
                        "priority"
                    ].map(priority_colors).apply(
                        lambda color: (
                            color if isinstance(color, list)
                            else [150, 150, 150]
                        )
                    )

                    view_state = pdk.ViewState(
                        latitude=hospital_map["latitude"].mean(),
                        longitude=hospital_map["longitude"].mean(),
                        zoom=12,
                        pitch=0
                    )

                    layer = pdk.Layer(
                        "ScatterplotLayer",
                        data=hospital_map,
                        get_position="[longitude, latitude]",
                        get_fill_color="color",
                        get_radius=180,
                        pickable=True,
                        auto_highlight=True
                    )

                    deck = pdk.Deck(
                        layers=[layer],
                        initial_view_state=view_state,
                        tooltip={
                            "html": """
                            <b>Hospital:</b> {name}<br/>
                            <b>Rank:</b> {rank}<br/>
                            <b>Distance:</b> {distance_km} km<br/>
                            <b>Priority:</b> {priority}
                            """
                        }
                    )

                    st.pydeck_chart(
                        deck,
                        use_container_width=True
                    )

                    st.caption(
                        "Green: High | Orange: Medium | Red: Low"
                    )

                else:

                    st.info(
                        "No valid hospital coordinates available."
                    )

                st.divider()

                # DRIVING ROUTE SELECTION

                st.subheader("Driving Route to Selected Hospital")

                hospital_options = list(range(len(hospitals)))

                with st.form("driving_route_form"):

                    selected_hospital_index = st.selectbox(
                        "Choose a destination hospital",
                        hospital_options,
                        format_func=lambda i: (
                            f'{hospitals[i]["rank"]}. '
                            f'{hospitals[i]["name"]} - '
                            f'{hospitals[i].get("distance_km", "N/A")} km'
                        )
                    )

                    calculate_route = st.form_submit_button(
                        "Calculate Driving Route"
                    )

                if calculate_route:

                    destination = hospitals[selected_hospital_index]

                    with st.spinner(
                        "Calculating driving route..."
                    ):

                        route_result = get_driving_route(
                            latitude,
                            longitude,
                            float(destination["latitude"]),
                            float(destination["longitude"])
                        )

                    if route_result is not None:

                        st.session_state["route_result"] = route_result

                        st.session_state["route_destination"] = (
                            destination["name"]
                        )

                # DISPLAY ROUTE

                route_result = st.session_state.get(
                    "route_result"
                )

                if route_result is not None:

                    route = route_result.get(
                        "recommended_route",
                        {}
                    )

                    if route:

                        st.success(
                            "Driving route calculated to "
                            + st.session_state.get(
                                "route_destination",
                                "selected hospital"
                            )
                        )

                        col1, col2 = st.columns(2)

                        col1.metric(
                            "Road Distance",
                            f'{route.get("distance_km", "N/A")} km'
                        )

                        duration = route.get("duration_minutes")

                        if duration is not None:
                            duration_text = f"{duration:.1f} minutes"
                        else:
                            duration_text = "Unavailable"

                        col2.metric(
                            "Estimated Travel Time",
                            duration_text
                        )

                        st.subheader("Driving Instructions")

                        instructions = route.get(
                            "instructions", []
                        )

                        if instructions:

                            for index, instruction in enumerate(
                                instructions,
                                start=1
                            ):

                                st.write(
                                    f"{index}. {instruction}"
                                )

                        else:

                            st.info(
                                "No turn-by-turn instructions returned."
                            )

                        alternatives = route_result.get(
                            "alternative_routes",
                            []
                        )

                        if alternatives:

                            st.subheader("Alternative Routes")

                            for alternative in alternatives:

                                st.write(
                                    f'Route {alternative.get("route_number", "?")}: '
                                    f'{alternative.get("distance_km", "N/A")} km | '
                                    f'{alternative.get("duration_minutes", "N/A")} minutes'
                                )

                        notice = route_result.get("notice")

                        if notice:
                            st.info(notice)

                        # ROUTE MAP

                        geometry = route.get("geometry", {})

                        coordinates = geometry.get(
                            "coordinates", []
                        )

                        if coordinates:

                            route_layer = pdk.Layer(
                                "PathLayer",
                                data=[{"path": coordinates}],
                                get_path="path",
                                get_color=[38, 123, 85],
                                width_min_pixels=5,
                                pickable=True
                            )

                            accident_marker = pdk.Layer(
                                "ScatterplotLayer",
                                data=[{
                                    "position": [
                                        longitude,
                                        latitude
                                    ],
                                    "name": "Accident Location"
                                }],
                                get_position="position",
                                get_fill_color=[255, 50, 50],
                                get_radius=200,
                                pickable=True
                            )

                            destination_data = route_result.get(
                                "destination"
                            )

                            if destination_data:

                                destination_marker = pdk.Layer(
                                    "ScatterplotLayer",
                                    data=[{
                                        "position": [
                                            destination_data["longitude"],
                                            destination_data["latitude"]
                                        ],
                                        "name": "Hospital"
                                    }],
                                    get_position="position",
                                    get_fill_color=[0, 180, 80],
                                    get_radius=200,
                                    pickable=True
                                )

                                route_layers = [
                                    route_layer,
                                    accident_marker,
                                    destination_marker
                                ]

                            else:

                                route_layers = [
                                    route_layer,
                                    accident_marker
                                ]

                            route_deck = pdk.Deck(
                                layers=route_layers,
                                initial_view_state=pdk.ViewState(
                                    latitude=latitude,
                                    longitude=longitude,
                                    zoom=12,
                                    pitch=0
                                ),
                                tooltip={"text": "{name}"}
                            )

                            st.subheader(
                                "Accident-to-Hospital Driving Route"
                            )

                            st.pydeck_chart(
                                route_deck,
                                use_container_width=True
                            )

                        else:

                            st.warning(
                                "The route API did not return map geometry."
                            )

                    else:

                        st.warning(
                            "The route API returned an unexpected response."
                        )

            else:

                st.info(
                    "No mapped hospitals found within the search radius."
                )

            notice = result.get("notice")

            if notice:
                st.caption(notice)


# ==================================================
# 10. AI VIDEO ANALYSIS
# ==================================================

elif page == "AI Video Analysis":

    st.header("AI-Assisted Accident Video Analysis")

    st.warning(
        "This prototype detects road objects. "
        "It does not independently confirm accidents."
    )

    uploaded_video = st.file_uploader(
        "Upload a road or dashcam video",
        type=["mp4", "avi", "mov", "mkv"]
    )

    if uploaded_video is not None:

        st.video(uploaded_video)

        if st.button("Analyze Video"):

            with st.spinner(
                "AI is analyzing video frames..."
            ):

                try:

                    response = requests.post(
                        f"{API_BASE}/video/analyze",
                        files={
                            "file": (
                                uploaded_video.name,
                                uploaded_video.getvalue(),
                                uploaded_video.type
                            )
                        },
                        timeout=300
                    )

                    response.raise_for_status()

                    result = response.json()["analysis"]

                    st.success(
                        "Video analysis completed!"
                    )

                    st.subheader("Analysis Summary")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Video Duration",
                        f'{result["video_duration_seconds"]} sec'
                    )

                    col2.metric(
                        "Total Frames",
                        result["total_frames"]
                    )

                    col3.metric(
                        "Analyzed Frames",
                        result["analyzed_frames"]
                    )

                    st.subheader("Detected Objects")

                    st.json(
                        result["object_summary"]
                    )

                    st.subheader("Frame-by-Frame Results")

                    frame_df = pd.DataFrame(
                        result["frame_results"]
                    )

                    st.dataframe(
                        frame_df,
                        use_container_width=True
                    )

                    csv_data = frame_df.to_csv(
                        index=False
                    )

                    st.download_button(
                        label="Download Analysis CSV",
                        data=csv_data,
                        file_name="sahaayaroute_video_analysis.csv",
                        mime="text/csv"
                    )

                    json_data = json.dumps(
                        result,
                        indent=4
                    )

                    st.download_button(
                        label="Download Analysis JSON",
                        data=json_data,
                        file_name="sahaayaroute_video_analysis.json",
                        mime="application/json"
                    )

                    notice = result.get("notice")

                    if notice:
                        st.info(notice)

                except requests.RequestException as error:

                    st.error(
                        f"Video analysis request failed: {error}"
                    )

                except (KeyError, ValueError) as error:

                    st.error(
                        f"Unexpected analysis response: {error}"
                    )


# ==================================================
# 11. EMERGENCY RESPONSE SUMMARY
# ==================================================

elif page == "Emergency Response Summary":

    render_emergency_summary(API_BASE)


# ==================================================
# 12. ACCIDENT SEVERITY ASSESSMENT
# ==================================================

elif page == "Accident Severity Assessment":

    render_severity_assessment(API_BASE)


# ==================================================
# 13. FOOTER
# ==================================================

st.divider()
with st.container(border=True):
    st.markdown("**SAHAAYAROUTE AI**")
    st.caption(
        "Intelligent Accident Detection & Emergency Response Coordination"
    )
    st.caption("Healthcare Fresh Dashboard")
