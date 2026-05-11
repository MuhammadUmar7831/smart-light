# generate_dataset.py

import pandas as pd
from datetime import datetime, timedelta
import random

rows = []

start_date = datetime(2025, 1, 1)

# 52 weeks of hourly data
hours = 52 * 7 * 24

for i in range(hours):

    current = start_date + timedelta(hours=i)

    hour = current.hour
    day_of_week = current.weekday()

    weekend = 1 if day_of_week >= 5 else 0

    # Traffic probability based on hour
    if hour in [7, 8, 9, 17, 18, 19]:
        traffic_probability = 0.85

    elif 0 <= hour <= 5:
        traffic_probability = 0.10

    else:
        traffic_probability = 0.40

    # Weekends slightly less traffic
    if weekend:
        traffic_probability *= 0.7

    # Generate target
    is_vehicle = 1 if random.random() < traffic_probability else 0

    rows.append({
        "timestamp": current.isoformat(),
        "hour": hour,
        "day_of_week": day_of_week,
        "is_vehicle": is_vehicle
    })

df = pd.DataFrame(rows)

df.to_csv("traffic_dataset.csv", index=False)

print("Dataset generated successfully")
print(df.head())