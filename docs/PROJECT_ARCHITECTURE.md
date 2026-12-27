# SKYORA — Project Architecture

## 1. Project Overview

**Project Name:** SKYORA  
**Project Type:** Weather Intelligence Platform

SKYORA is a web-based weather application that combines live weather information, weather forecasts, historical climate analytics and machine-learning experiments.

The application will provide users with an interactive platform to explore weather conditions and understand historical weather patterns.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python Flask |
| Weather API | Open-Meteo |
| Machine Learning | R |
| ML Algorithm | Random Forest |
| Data | CSV |
| Charts | Chart.js |
| Version Control | Git and GitHub |

## 3. Team Responsibilities

### Member 1 — Project Lead and Backend Developer
- Develop Flask backend.
- Integrate live weather API.
- Implement backend API routes.
- Handle errors and validation.
- Integrate frontend, analytics and ML modules.
- Manage GitHub integration.

### Member 2 — Frontend Developer
- Develop the complete web dashboard.
- Create responsive HTML and CSS.
- Implement JavaScript functionality.
- Display live weather and forecasts.
- Integrate charts and backend APIs.
- Handle loading and error states.

### Member 3 — Machine Learning Developer
- Inspect and prepare the weather dataset.
- Develop Random Forest experiments using R.
- Perform chronological train/test splitting.
- Evaluate the model using MAE, RMSE and R².
- Document model limitations and results.

### Member 4 — Historical Data Analyst and Tester
- Inspect and clean historical weather data.
- Perform historical weather analysis.
- Analyze temperature and rainfall trends.
- Generate analytical outputs.
- Test application functionality and report bugs.

## 4. Application Modules

1. Live Weather
2. Seven-Day Weather Forecast
3. Historical Weather Analytics
4. Machine Learning Experiments
5. Interactive Weather Charts
6. Responsive Dashboard

## 5. Backend Integration Rules

The Flask backend will be the central communication layer.

Frontend JavaScript will communicate with Flask using HTTP API requests.

The initial API contract will be finalized by Member 1 and shared with all team members before parallel development.

No member should independently invent or change API endpoint names or response formats.

## 6. Machine Learning Rules

- Inspect the actual dataset before writing model code.
- Never assume CSV column names.
- Use chronological train/test splitting for time-series data.
- Avoid data leakage.
- Distinguish historical estimation from future forecasting.
- Report actual evaluation results only.
- Document limitations honestly.

## 7. GitHub Collaboration

Repository: https://github.com/savagarsanket/SKYORA

Main branch: main

Individual branches:

- backend-module — Member 1
- frontend-module — Member 2
- ml-module — Member 3
- analytics-module — Member 4

All work must be reviewed before merging into main.

## 8. Development Rules

- All four members contribute to the same SKYORA application.
- Do not create separate competing applications.
- Do not modify another member's files without coordination.
- Do not overwrite original datasets.
- Test individual modules before integration.
- Keep code readable and documented.
- Commit genuine work under each member's own GitHub account.

## 9. Final Objective

Deliver one integrated, functional and well-documented weather intelligence application named SKYORA.