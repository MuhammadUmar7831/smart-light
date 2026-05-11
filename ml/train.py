# train_model.py

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# =========================================
# LOAD DATASET
# =========================================

df = pd.read_csv("traffic_dataset.csv")

print("Dataset loaded")
print(df.head())

# =========================================
# FEATURES & TARGET
# =========================================

X = df[[
    "hour",
    "day_of_week"
]]

y = df["is_vehicle"]

# =========================================
# SPLIT DATA
# =========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# =========================================
# CREATE MODEL
# =========================================

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# =========================================
# TRAIN MODEL
# =========================================

print("\nTraining model...")

model.fit(X_train, y_train)

print("Training complete")

# =========================================
# TEST MODEL
# =========================================

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nAccuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(y_test, predictions))

# =========================================
# SAVE MODEL
# =========================================

joblib.dump(model, "vehicle_model.pkl")

print("\nModel saved as vehicle_model.pkl")