# 🛡️ Insurance Premium Category Predictor

This repository contains the complete solution for the **Insurance Premium Category Predictor**, divided into two main components:
- **Backend**: A machine learning inference API built with FastAPI and Scikit-Learn.
- **Frontend**: An interactive web application built with Streamlit.

## 📂 Project Structure

```text
.
├── backend/
│   ├── app.py                   # FastAPI application entry point
│   ├── Model/                   # Pre-trained ML model and prediction scripts
│   ├── config/                  # Configuration mappings (e.g., city tiers)
│   ├── schema/                  # Pydantic schemas for request validation
│   ├── Dockerfile               # Docker configuration for the backend
│   └── requirements.txt         # Backend dependencies
└── frontend/
    ├── app.py                   # Streamlit web application
    └── requirements.txt         # Frontend dependencies
```

## 🚀 Getting Started

### 1. Backend Setup (FastAPI)

Navigate to the backend directory, install dependencies, and run the server.

```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8001 --reload
```
The backend API will be available at `http://127.0.0.1:8001`.
*Alternatively, you can build and run it using the provided `Dockerfile`.*

### 2. Frontend Setup (Streamlit)

In a new terminal, navigate to the frontend directory, install dependencies, and start the Streamlit app.

```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```
The application will open in your browser, connecting to the backend (configurable via the sidebar).

## 📡 API Endpoints (Backend)

- `GET /health` : Returns backend health status and model version.
- `GET /` : Root endpoint.
- `POST /predict` : Expects a JSON payload with user profile details and returns the predicted insurance premium category along with probabilities.

## 🛠️ Built With

- **[FastAPI](https://fastapi.tiangolo.com/)**: High-performance backend framework.
- **[Streamlit](https://streamlit.io/)**: Interactive frontend framework.
- **[Scikit-Learn](https://scikit-learn.org/)**: Machine learning modeling.
- **[Pandas](https://pandas.pydata.org/)**: Data manipulation and analysis.
