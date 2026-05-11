from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
from typing import List
import pandas as pd
import joblib

from db import get_db
from mqtt_comm import start_mqtt
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Smart Light IoT API")

model = joblib.load("ml/vehicle_model.pkl")

# Start MQTT in background
start_mqtt()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------
# MODELS
# -------------------------


class SensorData(BaseModel):
    motion: bool
    ldr: int
    brightness: int
    timestamp: datetime


class PredictionInput(BaseModel):
    hour: int
    day_of_week: int
    weekend: int
    ldr: int
    brightness: int
    motion: int


# -------------------------
# API ROUTES
# -------------------------


@app.get("/")
def root():
    return {"message": "Smart Light API running"}


@app.get("/sensor-data")
def get_data():

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sensor_data ORDER BY id DESC")
        rows = cursor.fetchall()

        return [dict(r) for r in rows]


@app.post("/predict")
def predict(data: PredictionInput):
    # hour (24h), day(1,2,3,..)
    df = pd.DataFrame([data.dict()])

    result = model.predict(df)[0]

    return {"is_vehicle": bool(result)}
