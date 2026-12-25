
import streamlit as st
import pandas as pd
import requests
import json

st.set_page_config(
    page_title="SahaayaRoute AI",
    page_icon="🚑",
    layout="wide"
)

API_BASE = "http://127.0.0.1:8000/api"

st.title("SahaayaRoute AI")
st.subheader("Emergency Response Coordination Dashboard")
st.caption("Accident reporting | Incident monitoring | Nearby hospital identification")

# API helper functions
def get_accidents():
    try:
        response = requests.get(
            f"{API_BASE}/accidents/",
            timeout=10
        )
        response.raise_for_status()
        return response.json().get("incidents", [])
    except requests.RequestException:
        st.error("Cannot connect to the backend. Please start FastAPI.")
        return None


def get_hospitals(latitude, longitude):
    try:
        response = requests.get(
            f"{API_BASE}/hospitals/nearby",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "radius": 5000
            },
            timeout=45
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error(f"Hospital search failed: {error}")
        return None


# Sidebar
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    [
        "Dashboard",
        "Report Accident",
        "Nearby Hospitals",
        "AI Video Analysis"
    ]
)

# Dashboard
if page == "Dashboard":

    st.header("Incident Overview")

    incidents = get_accidents()

    if incidents is not None:

        total = len(incidents)

        pending = sum(
            1 for item in incidents
            if item["status"] == "pending_verification"
        )

        verified = sum(
            1 for item in incidents
            if item["status"] == "verified"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Reports", total)
        col2.metric("Pending Verification", pending)
        col3.metric("Verified Reports", verified)

        st.divider()

        st.subheader("Recent Accident Reports")

        if incidents:

            df = pd.DataFrame(incidents)

            display_columns = [
                "incident_id",
                "reporter_name",
                "latitude",
                "longitude",
                "severity",
                "status",
                "reported_at"
            ]

            st.dataframe(
                df[display_columns],
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Operator Incident Verification")

            if incidents:

                incident_options = {
                    item["incident_id"]: (
                        f'{item["reporter_name"]} | '
                        f'{item["severity"]} | '
                        f'{item["status"]}'
                    )
                    for item in incidents
                }

                selected_id = st.selectbox(
                    "Select an incident",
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
                st.info("No incidents available for review.")

            st.subheader("Incident Locations")

            map_df = df[["latitude", "longitude"]].rename(
                columns={
                    "latitude": "lat",
                    "longitude": "lon"
                }
            )

            st.map(map_df)

        else:
            st.info("No accident reports available yet.")

# Report Accident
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
                    st.error(f"Submission failed: {error}")

# Nearby Hospitals
elif page == "Nearby Hospitals":

    st.header("Nearby Hospital Identification")

    st.write(
        "Search for mapped hospitals and clinics near an accident location."
    )

    with st.form("hospital_form"):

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

        search = st.form_submit_button(
            "Find Nearby Hospitals"
        )

    if search:

        with st.spinner("Searching nearby medical facilities..."):

            result = get_hospitals(latitude, longitude)

        if result is not None:

            hospitals = result.get("hospitals", [])

            st.success(
                f"Found {len(hospitals)} mapped medical facilities."
            )

            if hospitals:

                hospital_df = pd.DataFrame(hospitals)

                st.dataframe(
                    hospital_df,
                    use_container_width=True,
                    hide_index=True
                )

                map_df = hospital_df[
                    ["latitude", "longitude"]
                ].rename(
                    columns={
                        "latitude": "lat",
                        "longitude": "lon"
                    }
                )

                st.subheader("Hospital Locations")
                st.map(map_df)

            else:
                st.info(
                    "No mapped hospitals found within the search radius."
                )

            st.caption(result.get("notice", ""))

# AI Video Analysis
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

                    st.success("Video analysis completed!")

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

                    st.json(result["object_summary"])

                    st.subheader("Frame-by-Frame Results")

                    st.subheader("Frame-by-Frame Results")
                    frame_df = pd.DataFrame(result["frame_results"])
                    st.dataframe(frame_df, use_container_width=True)
                    # Download CSV report
                    csv_data = frame_df.to_csv(index=False)
                    st.download_button(
                        label="Download Analysis CSV",
                        data=csv_data,
                        file_name="sahaayaroute_video_analysis.csv",
                        mime="text/csv"
                        )
                    # Download JSON report
                    json_data = json.dumps(result, indent=4)
                    st.download_button(
                        label="Download Analysis JSON",
                        data=json_data,
                        file_name="sahaayaroute_video_analysis.json",
                        mime="application/json"
                   )
                    st.info(result["notice"])

                except requests.RequestException as error:
                    st.error(
                        f"Video analysis request failed: {error}"
                    )


st.divider()

st.caption(
    "SahaayaRoute AI | Hackathon Prototype | "
    "Emergency reports require human verification."
)
