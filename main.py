import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
import sqlite3
from contextlib import contextmanager
from typing import List
import mqtt_comm

app = FastAPI(title="Smart Light IoT API")
model = joblib.load("ml/vehicle_model.pkl")

DB_NAME = "smart_light.db"


# --------------------------------
# Database Setup
# --------------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            motion BOOLEAN NOT NULL,
            ldr INTEGER NOT NULL,
            brightness INTEGER NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    try:
        yield conn
    finally:
        conn.close()


# Initialize DB
init_db()


# --------------------------------
# Pydantic Models
# --------------------------------
class SensorData(BaseModel):
    motion: bool
    ldr: int
    brightness: int
    timestamp: datetime


class SensorDataResponse(SensorData):
    id: int


# --------------------------------
# Routes
# --------------------------------

@app.get("/")
def root():
    return {
        "message": "Smart Light IoT API Running"
    }


# POST SENSOR DATA
@app.post("/sensor-data", response_model=SensorDataResponse)
def create_sensor_data(data: SensorData):

    with get_db() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO sensor_data (
                motion,
                ldr,
                brightness,
                timestamp
            )
            VALUES (?, ?, ?, ?)
        """, (
            data.motion,
            data.ldr,
            data.brightness,
            data.timestamp.isoformat()
        ))

        conn.commit()

        inserted_id = cursor.lastrowid

        return {
            "id": inserted_id,
            "motion": data.motion,
            "ldr": data.ldr,
            "brightness": data.brightness,
            "timestamp": data.timestamp
        }


# GET ALL SENSOR DATA
@app.get("/sensor-data", response_model=List[SensorDataResponse])
def get_all_sensor_data():

    with get_db() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM sensor_data
            ORDER BY id DESC
        """)

        rows = cursor.fetchall()

        return [dict(row) for row in rows]


# GET LATEST SENSOR DATA
@app.get("/sensor-data/latest", response_model=SensorDataResponse)
def get_latest_sensor_data():

    with get_db() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM sensor_data
            ORDER BY id DESC
            LIMIT 1
        """)

        row = cursor.fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="No sensor data found"
            )

        return dict(row)
    
    from pydantic import BaseModel

class PredictionInput(BaseModel):
    hour: int
    day_of_week: int
    weekend: int
    ldr: int
    brightness: int
    motion_duration: float
    motion: int


@app.post("/predict")
def predict_vehicle(data: PredictionInput):

    input_data = pd.DataFrame([{
        "hour": data.hour,
        "day_of_week": data.day_of_week,
        "weekend": data.weekend,
        "ldr": data.ldr,
        "brightness": data.brightness,
        "motion_duration": data.motion_duration,
        "motion": data.motion
    }])

    prediction = model.predict(input_data)[0]

    return {
        "is_vehicle": bool(prediction)
    }