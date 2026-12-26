
# SahaayaRoute AI
### Intelligent Accident Detection and Emergency Response Coordination Platform

SahaayaRoute AI is a road safety and emergency response coordination platform designed to support faster coordination after road accidents.

The platform combines computer vision-based road object detection, accident reporting, nearby healthcare facility discovery, driving route calculation, and explainable accident severity assessment in one application.

## Problem Statement

After a road accident, identifying nearby healthcare facilities and coordinating an appropriate response can be challenging. Delays in accessing relevant information may affect emergency response coordination.

SahaayaRoute AI aims to organize important accident information and provide tools that support emergency response planning.

## Key Features

### 1. Accident Reporting and Verification
- Submit accident reports through a web dashboard.
- Store incident details in an SQLite database.
- Retrieve accident records.
- Allow operators to verify or reject reported incidents.

### 2. AI-Based Video Object Detection
- Upload road videos for analysis.
- Use YOLO and OpenCV for object detection.
- Identify road objects such as cars, buses and people.
- Display detection results.
- Export analysis results in CSV and JSON formats.

### 3. Nearby Hospital Discovery
- Find mapped healthcare facilities near an accident location.
- Retrieve facility details using OpenStreetMap data.
- Calculate geographical distances using the Haversine formula.
- Rank returned facilities by distance.

### 4. Driving Route Calculation
- Calculate driving routes between an accident location and a selected hospital.
- Display recommended and alternative routes.
- Show route distance, estimated duration and driving instructions.
- Visualize the route on an interactive map.

### 5. Accident Severity Assessment
- Collect reported observations about an accident.
- Identify urgent indicators such as injuries, unconscious persons, trapped persons, fire or hazardous spills.
- Generate an explainable rule-based assessment.
- Store assessment history permanently in SQLite.

### 6. Emergency Response Coordination
- Combine accident information, nearby healthcare facilities and route information.
- Display the selected hospital and driving route.
- Track emergency coordination progress.
- Generate downloadable emergency response reports.
- Prepare emergency notification messages for manual sharing.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | SQLite |
| Computer Vision | OpenCV, YOLO |
| Maps | PyDeck, OpenStreetMap |
| Route Calculation | OSRM |
| Data Processing | Pandas |
| API Testing | Swagger UI |
| Version Control | Git, GitHub |

## Project Architecture

```text
SahaayaRoute-AI/
│
├── app.py
│
├── backend/
│   ├── main.py
│   ├── accident.py
│   ├── hospitals.py
│   ├── database.py
│   ├── video_analysis.py
│   ├── routes.py
│   └── severity.py
│
├── frontend/
│   ├── dashboard.py
│   ├── reporting.py
│   ├── maps.py
│   ├── emergency_summary.py
│   └── severity_assessment.py
│
├── ai/
│   ├── detection.py
│   ├── video_analysis.py
│   └── severity_assessment.py
│
├── data/
├── tests/
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites
- Python installed
- Git installed
- Internet connection for external map, hospital and routing services

### 1. Clone the Repository

```bash
git clone https://github.com/donasripamarthi/SahaayaRoute-AI.git
```

### 2. Open the Project Directory

```bash
cd SahaayaRoute-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Start the FastAPI Backend

Open the first terminal:

```bash
uvicorn backend.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Start the Streamlit Frontend

Open a second terminal, activate the virtual environment and execute:

```bash
streamlit run app.py
```

The application will open in your browser.

## Database

The application uses SQLite for persistent incident and severity assessment storage.

The database is initialized by the backend and stored at:

```text
data/sahaayaroute.db
```

## API Modules

| API Module | Purpose |
|---|---|
| Accident API | Create, retrieve and update accident reports |
| Hospital API | Discover nearby healthcare facilities |
| Route API | Calculate driving routes |
| Video API | Analyze uploaded road videos |
| Severity API | Save and retrieve severity assessments |

## Important Limitations

- YOLO detects objects in video frames; object detection alone does not establish that an accident occurred.
- Severity assessment is a rule-based decision-support feature, not a medically validated diagnosis.
- Hospital recommendations are based on mapped facility information and distance. Availability, emergency capability and treatment capacity are not verified.
- Route estimates use the OSRM routing service and do not account for live traffic, road closures or emergency vehicle restrictions.
- Emergency notifications are prepared for manual sharing; the application does not automatically dispatch emergency services.
- Human verification is important before acting on reported information.

This project is a prototype intended to support emergency response coordination. It is not a replacement for emergency services or professional medical assessment.

## Future Enhancements

- Integrate more advanced accident-event recognition models.
- Explore real-time road camera analysis.
- Integrate verified emergency service and hospital information.
- Add secure authentication and role-based access control.
- Explore live traffic-aware routing.
- Improve emergency notification and coordination workflows.

## Contributors

Developed as a team project for the Road Safety Innovation Challenge.

## Repository

GitHub: https://github.com/donasripamarthi/SahaayaRoute-AI

---

**SahaayaRoute AI – Supporting Smarter Road Safety and Emergency Response Coordination.**
