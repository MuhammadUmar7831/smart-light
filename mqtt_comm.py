import json
import paho.mqtt.client as mqtt
from datetime import datetime
import ssl

BROKER = "ef6c9e76b3ac494fb7152d7b084b3890.s1.eu.hivemq.cloud"
PORT = 8883

USERNAME = "l227831"
PASSWORD = "Lahore78"

TOPIC = "smartlight/test"


def on_connect(client, userdata, flags, rc):

    if rc == 0:
        print("Connected successfully")

        client.subscribe(TOPIC)

    else:
        print("Connection failed:", rc)


def on_message(client, userdata, msg):
     if msg.topic == "smartlight/sensor-data":
        save_sensor_data(msg)

    print("Received:", msg.payload.decode())


client = mqtt.Client()

client.username_pw_set(USERNAME, PASSWORD)

# Enable SSL/TLS
client.tls_set(tls_version=ssl.PROTOCOL_TLS)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT)

client.loop_forever()


def save_sensor_data(msg):
    try:

        payload = json.loads(msg.payload.decode())

        print("\nReceived message:")
        print(payload)

        motion = payload.get("motion")
        ldr = payload.get("ldr")
        brightness = payload.get("brightness")

        timestamp = payload.get(
            "timestamp",
            datetime.now().isoformat()
        )

        # Save to SQLite
        conn = sqlite3.connect(DB_NAME)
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
            motion,
            ldr,
            brightness,
            timestamp
        ))

        conn.commit()
        conn.close()

        print("Saved to database successfully")

    except Exception as e:
        print("Error:", e)
