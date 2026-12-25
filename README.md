# AI-Based Predictive Maintenance System for Industrial Machines

## Project Overview

This project presents an AI-based predictive maintenance prototype using an ESP32 microcontroller, multiple sensors, and a Random Forest machine learning algorithm.

The system monitors sensor readings, classifies machine operating conditions, and provides alerts through LED indicators and a buzzer. A Streamlit dashboard displays live sensor readings and predicted conditions.

**This is an academic prototype developed to demonstrate machine-condition monitoring and classification. It has not been deployed or validated on actual industrial machinery.**

## Objectives

- Acquire and prepare sensor data representing different machine operating conditions.
- Develop and train a Random Forest classifier to identify four operating conditions.
- Provide real-time alerts through LEDs, a buzzer, and a live monitoring dashboard with data logging.

## Technologies Used

**Hardware**
- ESP32 development board
- MPU sensor
- Vibration sensor
- Sound sensor
- LEDs and buzzer

**Software and Libraries**
- Python
- Arduino IDE
- Streamlit
- NumPy
- Pandas
- Scikit-learn
- Joblib
- PySerial
- Matplotlib

## System Architecture

1. Sensors collect machine-condition readings.
2. ESP32 acquires the sensor data.
3. Sensor readings are transmitted to the computer through USB serial communication.
4. Python processes the readings using a trained Random Forest model.
5. The predicted condition is sent back to the ESP32.
6. LEDs and a buzzer provide alerts.
7. A Streamlit dashboard displays live readings and predictions.

## Machine Learning Model

The project uses a Random Forest classifier with the following configuration:

- Algorithm: Random Forest
- Number of estimators: 100
- Train-test split: 80:20
- Class balancing: Enabled

The model uses eight input features:

- Acceleration X, Y and Z
- Gyroscope X, Y and Z
- Vibration sensor digital output
- Sound sensor digital output

## Dataset

The dataset contains 7,191 labelled samples.

| Operating Condition | Samples |
|---|---:|
| Normal | 5,356 |
| Vibration | 198 |
| Sound | 308 |
| Movement | 1,329 |
| **Total** | **7,191** |

The dataset used for training is available in the Dataset/ directory of this repository.

## Model Performance

The Random Forest model achieved **99.93% accuracy** on the held-out test dataset.

This result represents the model's performance on the collected dataset and should not be interpreted as independently validated industrial performance.

## Alert Mechanism

| Predicted Condition | Indication |
|---|---|
| Normal | Green LED |
| Vibration Detected | Yellow LED and buzzer |
| Sound Detected | Yellow LED and buzzer |
| Movement Detected | Red LED and buzzer |

## Repository Structure

```text
AI-Based-Predictive-Maintenance-System/
│
├── Arduino/
│   └── Predictive_Maintenance_ML_Integration.ino
│
├── Python/
│   ├── dashboard.py
│   ├── live_predict.py
│   ├── train_model.py
│   └── predictive_maintenance_model.pkl
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Running the Project

1. Upload the ESP32 firmware from the Arduino folder using Arduino IDE.
2. Install the required Python libraries.
3. Connect the ESP32 to the computer through USB.
4. Configure the appropriate serial port in the Python scripts.
5. Run the live prediction script.
6. Start the Streamlit dashboard.

The exact installation commands and configuration details will be added after finalising the project dependencies.

## Limitations

- The system is a prototype and has not been tested on actual industrial machines.
- The classifier identifies four predefined operating conditions rather than predicting the exact time of future failure.
- The model requires validation using independent industrial datasets.
- Temperature monitoring and multi-machine monitoring are not currently implemented.

## Future Scope

- Integration of temperature sensors.
- Testing with real industrial machine datasets.
- Improved fault classification using time-based sensor features.
- Validation on actual industrial equipment.
- Expansion to multiple-machine monitoring.

## Project Gallery

### Hardware Setup
![Hardware Setup](Images/hardware_setup.jpeg)

### Live Monitoring Dashboard
![Streamlit Dashboard](Images/dashboard.png)

### Alert Demonstration
![Alert Demonstration](Images/alert_demo.jpeg)

### Final Prototype
![Final Prototype](Images/final_prototype.jpeg)

## Academic Project

**Project Title:** AI-Based Predictive Maintenance System for Industrial Machines

**Department:** Electronics and Communication Engineering

**Degree:** Bachelor of Engineering (B.E.)
