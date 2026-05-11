import json
import ssl
import paho.mqtt.client as mqtt
from datetime import datetime
from db import get_db

BROKER = "ef6c9e76b3ac494fb7152d7b084b3890.s1.eu.hivemq.cloud"
PORT = 8883

USERNAME = "l227831"
PASSWORD = "Lahore78"

TOPIC = "smartlight/sensor-data"


def save_sensor_data(payload):

    try:
        print("Received:", payload)
        # hour, day, result

        day_of_week = payload.get("day_of_week")
        hour = payload.get("hour")
        turn_on_light = payload.get("turn_on_light")

        timestamp = payload.get("timestamp", datetime.now().isoformat())

        with get_db() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO sensor_data (
                    day_of_week, hour, turn_on_light, timestamp
                )
                VALUES (?, ?, ?, ?)
            """,
                (day_of_week, hour, turn_on_light, timestamp),
            )

            conn.commit()

        print("Saved to DB")

    except Exception as e:
        print("DB Error:", e)


def on_connect(client, userdata, flags, rc):

    if rc == 0:
        print("MQTT Connected")
        client.subscribe(TOPIC)


def on_message(client, userdata, msg):

    if msg.topic == TOPIC:
        payload = json.loads(msg.payload.decode())
        save_sensor_data(payload)


def start_mqtt():

    client = mqtt.Client()

    client.username_pw_set(USERNAME, PASSWORD)
    client.tls_set()
    client.tls_insecure_set(True)

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT)
    client.loop_start()
