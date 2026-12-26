# SahaayaRoute AI

### Intelligent Accident Detection & Emergency Response Coordination

## Overview
SahaayaRoute AI is a Python-based road safety and emergency response coordination platform designed to support faster accident reporting, incident verification, nearby hospital discovery, and emergency route planning.

## Problem Statement
Accident victims may face delays in receiving assistance due to slow incident reporting, difficulty identifying nearby medical facilities, and lack of coordinated emergency response information.

## Our Solution
SahaayaRoute AI provides a centralized dashboard to manage accident reports, assess incident severity, identify nearby hospitals, and support route planning.

## Key Features
- **Incident Dashboard:** View accident reports and incident statistics.
- **Accident Reporting:** Submit accident details through a web interface.
- **Incident Verification:** Allow operators to verify or reject reported incidents.
- **Accident Mapping:** Visualize reported incidents geographically.
- **Nearby Hospital Finder:** Search and rank nearby medical facilities.
- **Driving Route Planning:** View routes, distances, and estimated travel information.
- **AI Video Analysis:** Upload accident videos for analysis and detection results.
- **Emergency Response Summary:** View emergency response information.
- **Accident Severity Assessment:** Assess accident severity through a dedicated module.

## Technology Stack
- Python
- Streamlit
- FastAPI
- SQLite
- Pandas
- PyDeck
- Requests

## Project Structure
```text
SahaayaRoute-AI/
├── backend/
├── frontend/
│   ├── dashboard.py
│   ├── emergency_summary.py
│   └── severity_assessment.py
├── data/
├── requirements.txt
└── README.md
```

## Installation and Execution

1. Clone the repository:
   ```bash
   git clone YOUR_GITHUB_REPOSITORY_URL
   ```

2. Navigate into the project:
   ```bash
   cd SahaayaRoute-AI
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the FastAPI backend using your actual backend entry-point:
   ```bash
   uvicorn backend.main:app --reload
   ```

5. Start the Streamlit dashboard in another terminal:
   ```bash
   streamlit run frontend/dashboard.py
   ```

## Important Note
This is a hackathon prototype. Hospital availability and emergency-service dispatch are not guaranteed. It does not automatically contact ambulance or emergency services.

## Team
**Team Name:** [Your Team Name]

**Team Members:** [Add all three team members]

## Future Enhancements
- Real-time accident detection using computer vision.
- Integration with verified emergency service providers.
- Live hospital bed and ambulance availability.
- GPS-based emergency notifications.
- Improved AI-powered severity prediction.

## Project Status
Developed as a Road Safety Hackathon project.
