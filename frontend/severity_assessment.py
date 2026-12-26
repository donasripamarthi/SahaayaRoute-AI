
import streamlit as st
import requests

from ai.severity_assessment import assess_accident_severity


def render_severity_assessment(API_BASE):

    st.title("AI-Assisted Accident Severity Assessment")

    st.write(
        "Assess reported accident conditions and associate "
        "the assessment with an existing accident."
    )

    st.warning(
        "Experimental prototype only. This is not a medical "
        "diagnosis or validated injury-severity prediction model."
    )

    # -----------------------------------------
    # 1. FETCH ACCIDENTS
    # -----------------------------------------

    st.subheader("1. Select Accident")

    try:
        response = requests.get(
            f"{API_BASE}/accidents/",
            timeout=15
        )
        response.raise_for_status()

        incidents = response.json().get("incidents", [])

    except requests.RequestException as error:
        st.error(f"Could not load accidents: {error}")
        return

    if not incidents:
        st.warning("No accident reports are available.")
        return

    incident_options = {
        (
            f"{item.get('incident_id')} | "
            f"{item.get('severity', 'Unknown')} | "
            f"{item.get('status', 'Unknown')}"
        ): item
        for item in incidents
    }

    selected_label = st.selectbox(
        "Choose an accident",
        list(incident_options.keys())
    )

    incident = incident_options[selected_label]

    incident_id = str(incident.get("incident_id"))

    st.info(f"Selected Accident ID: {incident_id}")

    # -----------------------------------------
    # 2. OBSERVATIONS
    # -----------------------------------------

    st.subheader("2. Accident Observations")

    people_injured = st.checkbox(
        "Injuries have been reported",
        key="severity_people_injured"
    )

    person_unconscious = st.checkbox(
        "A person is reported unconscious",
        key="severity_person_unconscious"
    )

    person_trapped = st.checkbox(
        "A person is trapped in a vehicle",
        key="severity_person_trapped"
    )

    visible_heavy_damage = st.checkbox(
        "Heavy vehicle damage is visible",
        key="severity_heavy_damage"
    )

    fire_or_smoke = st.checkbox(
        "Fire or smoke is present",
        key="severity_fire_smoke"
    )

    multiple_vehicles = st.checkbox(
        "Multiple vehicles are involved",
        key="severity_multiple_vehicles"
    )

    hazardous_spill = st.checkbox(
        "Hazardous material spill is reported",
        key="severity_hazardous_spill"
    )

    # -----------------------------------------
    # 3. ASSESS AND SAVE PERMANENTLY
    # -----------------------------------------

    st.subheader("3. Generate Assessment")

    if st.button(
        "Assess Reported Conditions",
        type="primary"
    ):

        result = assess_accident_severity(
            people_injured=people_injured,
            person_unconscious=person_unconscious,
            person_trapped=person_trapped,
            visible_heavy_damage=visible_heavy_damage,
            fire_or_smoke=fire_or_smoke,
            multiple_vehicles=multiple_vehicles,
            hazardous_spill=hazardous_spill
        )

        try:
            save_response = requests.post(
                f"{API_BASE}/severity/{incident_id}",
                json=result,
                timeout=15
            )

            save_response.raise_for_status()

            st.success(
                "Severity assessment saved permanently "
                "to the accident database!"
            )

        except requests.RequestException as error:
            st.error(
                f"Could not save assessment: {error}"
            )

            if hasattr(error, "response") and error.response is not None:
                st.error(error.response.text)

    # -----------------------------------------
    # 4. RETRIEVE ASSESSMENT HISTORY
    # -----------------------------------------

    st.divider()
    st.subheader("4. Saved Assessment History")

    try:
        history_response = requests.get(
            f"{API_BASE}/severity/{incident_id}",
            timeout=15
        )

        history_response.raise_for_status()

        assessments = history_response.json().get(
            "assessments", []
        )

    except requests.RequestException as error:
        st.error(
            f"Could not retrieve saved assessments: {error}"
        )
        return

    if not assessments:
        st.info(
            "No saved severity assessments exist for this accident."
        )
        return

    st.success(
        f"{len(assessments)} saved assessment(s) found."
    )

    # Display newest assessment first
    for index, result in enumerate(assessments):

        with st.expander(
            f"Assessment {index + 1} | {result['assessed_at']}",
            expanded=(index == 0)
        ):

            if result["urgent_indicators"]:
                st.error(result["assessment"])
            else:
                st.info(result["assessment"])

            st.markdown("### Reported Emergency Indicators")

            if result["urgent_indicators"]:
                for indicator in result["urgent_indicators"]:
                    st.write(f"- {indicator}")
            else:
                st.write(
                    "No listed urgent indicators were reported."
                )

            st.markdown("### Additional Observations")

            if result["observations"]:
                for observation in result["observations"]:
                    st.write(f"- {observation}")
            else:
                st.write("No additional observations recorded.")

            st.markdown("### Recommendation")
            st.info(result["recommendation"])

            st.caption(
                f"Operator review required: "
                f"{result['requires_operator_review']}"
            )

            st.caption(
                f"Assessment timestamp: {result['assessed_at']}"
            )

    st.warning(
        "All assessments require human review. "
        "The absence of reported indicators does not establish "
        "that an accident victim is safe."
    )
