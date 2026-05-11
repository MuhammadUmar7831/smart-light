# generate_dataset.py

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

rows = []

start_date = datetime(2025, 1, 1)

# 52 weeks hourly data
hours = 52 * 7 * 24

for i in range(hours):

    current = start_date + timedelta(hours=i)

    hour = current.hour
    day_of_week = current.weekday()

    weekend = 1 if day_of_week >= 5 else 0

    # Simulate ambient light
    if 6 <= hour <= 18:
        ldr = random.randint(300, 900)
    else:
        ldr = random.randint(0, 250)

    # Traffic patterns
    # Rush hours
    if hour in [7, 8, 9, 17, 18, 19]:
        traffic_probability = 0.8
    elif 0 <= hour <= 5:
        traffic_probability = 0.15
    else:
        traffic_probability = 0.4

    motion = random.random() < traffic_probability

    brightness = 255 if motion else 40

    motion_duration = round(random.uniform(1, 10), 2)

    # Vehicle prediction target
    if motion:
        if (
            hour in [7, 8, 9, 17, 18, 19]
            and motion_duration > 3
        ):
            is_vehicle = 1
        else:
            is_vehicle = random.choice([0, 1])
    else:
        is_vehicle = 0

    rows.append({
        "timestamp": current,
        "hour": hour,
        "day_of_week": day_of_week,
        "weekend": weekend,
        "ldr": ldr,
        "brightness": brightness,
        "motion_duration": motion_duration,
        "motion": int(motion),
        "is_vehicle": is_vehicle
    })

df = pd.DataFrame(rows)

df.to_csv("traffic_dataset.csv", index=False)

print("Dataset generated successfully")
print(df.head())