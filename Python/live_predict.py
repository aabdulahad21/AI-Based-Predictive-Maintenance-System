
import serial
import joblib
import pandas as pd
import time
from collections import deque, Counter

# Load the trained model
model = joblib.load("predictive_maintenance_model.pkl")

# Connect to ESP32
esp = serial.Serial("COM3", 115200, timeout=2)
time.sleep(2)

features = [
    "ax", "ay", "az",
    "gx", "gy", "gz",
    "vibration", "sound"
]

conditions = {
    0: "NORMAL",
    1: "VIBRATION DETECTED",
    2: "SOUND DETECTED",
    3: "MOVEMENT DETECTED"
}
last_prediction = -1
prediction_history = deque(maxlen=5)

print("LIVE PREDICTIVE MAINTENANCE MONITOR")
print("-----------------------------------")
print("Waiting for ESP32 sensor data...\n")

try:
    while True:
        line = esp.readline().decode("utf-8", errors="ignore").strip()

        if not line:
            continue

        values = line.split(",")

        if len(values) != 8:
            continue

        try:
            numbers = [float(value) for value in values]
        except ValueError:
            continue

        data = pd.DataFrame([numbers], columns=features)

        raw_prediction = int(model.predict(data)[0])

        print("Live values:", numbers)
        print("Probabilities:", dict(zip(model.classes_, model.predict_proba(data)[0].round(3))))

        print("Raw prediction:", conditions.get(raw_prediction, "UNKNOWN"))

        prediction_history.append(raw_prediction)

        prediction = last_prediction

        if len(prediction_history) == 5:
            prediction = Counter(prediction_history).most_common(1)[0][0]

            if prediction != last_prediction:
                esp.write(f"{prediction}\n".encode())
                last_prediction = prediction

        print(
            "Vibration:", int(numbers[6]),
            "| Sound:", int(numbers[7]),
            "| Prediction:", conditions.get(int(prediction), "UNKNOWN")
        )
        print("-----------------------------------")

except KeyboardInterrupt:
    print("\nMonitoring stopped.")

finally:
    esp.close()
