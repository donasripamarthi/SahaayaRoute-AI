
def assess_accident_severity(
    people_injured,
    person_unconscious,
    person_trapped,
    visible_heavy_damage,
    fire_or_smoke,
    multiple_vehicles,
    hazardous_spill
):
    """
    Rule-based assessment of reported emergency indicators.

    This does not diagnose injuries or predict medical severity.
    """

    urgent_indicators = []
    observations = []

    if people_injured:
        urgent_indicators.append("Injuries have been reported.")

    if person_unconscious:
        urgent_indicators.append("An unconscious person has been reported.")

    if person_trapped:
        urgent_indicators.append("A person is reported trapped.")

    if visible_heavy_damage:
        urgent_indicators.append("Heavy vehicle damage is reported.")

    if fire_or_smoke:
        urgent_indicators.append("Fire or smoke is reported.")

    if multiple_vehicles:
        observations.append("Multiple vehicles are involved.")

    if hazardous_spill:
        urgent_indicators.append("A hazardous material spill is reported.")

    if urgent_indicators:
        assessment = "URGENT INDICATORS REPORTED"
        recommendation = (
            "Seek emergency assistance immediately. "
            "Do not delay assistance while waiting for this assessment."
        )
    else:
        assessment = "SEVERITY UNDETERMINED"
        recommendation = (
            "The available observations do not establish safety "
            "or injury severity. Arrange appropriate emergency evaluation."
        )

    return {
        "assessment": assessment,
        "urgent_indicators": urgent_indicators,
        "observations": observations,
        "recommendation": recommendation,
        "requires_operator_review": True
    }
