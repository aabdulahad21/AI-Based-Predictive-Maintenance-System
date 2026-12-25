
import streamlit as st
import serial
import joblib
import pandas as pd
import csv
import os
import time

from pathlib import Path
from datetime import datetime
from collections import deque, Counter

# ---------------- CONFIGURATION ----------------

PORT = "COM3"
BAUD_RATE = 115200

FEATURES = [
    "ax", "ay", "az",
    "gx", "gy", "gz",
    "vibration", "sound"
]

CONDITIONS = {
    0: "NORMAL",
    1: "VIBRATION DETECTED",
    2: "SOUND DETECTED",
    3: "MOVEMENT DETECTED"
}

LOG_FILE = Path(__file__).with_name("live_predictions.csv")

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Predictive Maintenance System",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Predictive Maintenance System")
st.caption("ESP32 + Random Forest Machine Learning")

# ---------------- LOAD MODEL ----------------

@st.cache_resource
def load_model():
    model_path = Path(__file__).with_name(
        "predictive_maintenance_model.pkl"
    )
    return joblib.load(model_path)

model = load_model()

# ---------------- SESSION STATE ----------------

if "ser" not in st.session_state:
    st.session_state.ser = None

if "history" not in st.session_state:
    st.session_state.history = deque(maxlen=5)

if "last_sent" not in st.session_state:
    st.session_state.last_sent = -1

if "latest" not in st.session_state:
    st.session_state.latest = None

if "readings" not in st.session_state:
    st.session_state.readings = []

# ---------------- CONNECTION ----------------

st.subheader("ESP32 Connection")

if st.button("Connect ESP32"):
    try:
        if st.session_state.ser is not None:
            st.session_state.ser.close()

        st.session_state.ser = serial.Serial(
            PORT, BAUD_RATE, timeout=0.1
        )

        st.session_state.history.clear()
        st.session_state.last_sent = -1
        st.session_state.latest = None
        st.session_state.readings = []

        time.sleep(2)
        st.success("ESP32 connected successfully!")

    except Exception as e:
        st.error(f"Connection failed: {e}")

if st.button("Disconnect ESP32"):
    if st.session_state.ser is not None:
        st.session_state.ser.close()
        st.session_state.ser = None
        st.success("ESP32 disconnected.")

# ---------------- DASHBOARD ----------------

@st.fragment(run_every=0.5)
def live_dashboard():

    ser = st.session_state.ser

    if ser is None or not ser.is_open:
        st.info("Connect the ESP32 to start live monitoring.")
        return

    new_data = False

    for _ in range(30):

        if ser.in_waiting == 0:
            break

        line = ser.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        values = line.split(",")

        if len(values) != 8:
            continue

        try:
            numbers = [float(x) for x in values]
        except ValueError:
            continue

        sensor_data = pd.DataFrame(
            [numbers], columns=FEATURES
        )

        raw_prediction = int(model.predict(sensor_data)[0])

        st.session_state.history.append(raw_prediction)

        if len(st.session_state.history) == 5:

            prediction = Counter(
                st.session_state.history
            ).most_common(1)[0][0]

            # Send changed prediction to ESP32
            if prediction != st.session_state.last_sent:

                ser.write(f"{prediction}\n".encode())
                st.session_state.last_sent = prediction

            condition = CONDITIONS[prediction]

            vibration_status = int(numbers[6])
            sound_status = int(numbers[7])

            timestamp = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            st.session_state.latest = {
                "time": timestamp,
                "condition": condition,
                "prediction": prediction,
                "ax": numbers[0],
                "ay": numbers[1],
                "az": numbers[2],
                "gx": numbers[3],
                "gy": numbers[4],
                "gz": numbers[5],
                "vibration": vibration_status,
                "sound": sound_status
            }

            st.session_state.readings.append({
                "Time": datetime.now(),
                "Acceleration X": numbers[0],
                "Acceleration Y": numbers[1],
                "Acceleration Z": numbers[2],
                "Gyroscope X": numbers[3],
                "Gyroscope Y": numbers[4],
                "Gyroscope Z": numbers[5]
            })

            st.session_state.readings = (
                st.session_state.readings[-100:]
            )

            # Save prediction and sensor readings
            file_exists = LOG_FILE.exists()

            with open(LOG_FILE, "a", newline="") as file:
                writer = csv.writer(file)

                if not file_exists:
                    writer.writerow([
                        "Timestamp", *FEATURES,
                        "Prediction", "Condition"
                    ])

                writer.writerow([
                    timestamp, *numbers,
                    prediction, condition
                ])

            new_data = True

    # Display current condition
    st.subheader("Live Machine Condition")

    latest = st.session_state.latest

    if latest is None:
        st.info("Waiting for valid sensor readings...")
        return

    condition = latest["condition"]

    if condition == "NORMAL":
        st.success("🟢 NORMAL - System operating normally")
    elif condition in (
        "VIBRATION DETECTED", "SOUND DETECTED"
    ):
        st.warning(f"🟡 WARNING - {condition}")
    else:
        st.error(f"🔴 CRITICAL - {condition}")

    st.caption(f"Last update: {latest['time']}")

    # Sensor values
    st.subheader("Sensor Readings")

    c1, c2, c3 = st.columns(3)

    c1.metric("Acceleration X", f"{latest['ax']:.3f} g")
    c2.metric("Acceleration Y", f"{latest['ay']:.3f} g")
    c3.metric("Acceleration Z", f"{latest['az']:.3f} g")

    c4, c5, c6 = st.columns(3)

    c4.metric("Gyroscope X", f"{latest['gx']:.2f} °/s")
    c5.metric("Gyroscope Y", f"{latest['gy']:.2f} °/s")
    c6.metric("Gyroscope Z", f"{latest['gz']:.2f} °/s")

    c7, c8 = st.columns(2)

    c7.metric(
        "Vibration Sensor",
        "Detected" if latest["vibration"] == 1 else "Normal"
    )

    c8.metric(
        "Sound Sensor",
        "Detected" if latest["sound"] == 0 else "Normal"
    )

    # Live graphs
    st.subheader("Live Sensor Graphs")

    if st.session_state.readings:
        graph_data = pd.DataFrame(
            st.session_state.readings
        ).set_index("Time")

        st.line_chart(
            graph_data[
                ["Acceleration X", "Acceleration Y", "Acceleration Z"]
            ]
        )

        st.line_chart(
            graph_data[
                ["Gyroscope X", "Gyroscope Y", "Gyroscope Z"]
            ]
        )

    st.caption(
        "Recent readings are displayed above. "
        "All accepted predictions are saved to live_predictions.csv."
    )


live_dashboard()
