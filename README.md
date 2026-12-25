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
├── Dataset/
│   └── sensor_data.csv
│
├── Images/
│   ├── hardware_setup.jpeg
│   ├── dashboard.png
│   ├── alert_demo.jpeg
│   └── final_prototype.jpeg
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Running the Project

### 1. Clone the Repository

```bash
git clone https://github.com/aabdulahad21/AI-Based-Predictive-Maintenance-System.git
cd AI-Based-Predictive-Maintenance-System
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Upload ESP32 Firmware

- Open `Arduino/Predictive_Maintenance_ML_Integration.ino` in Arduino IDE.
- Select the appropriate ESP32 board and COM port.
- Upload the firmware to the ESP32.

### 5. Configure Serial Communication

- Connect the ESP32 to the computer using a USB cable.
- Check the assigned COM port in Device Manager.
- Update the serial port setting in `Python/dashboard.py` if required.
- Close Arduino Serial Monitor before starting the dashboard.

### 6. Start the Dashboard

Run the following command from the repository's root directory:

```bash
python -m streamlit run Python/dashboard.py
```

Open the dashboard in the browser, click **Connect ESP32**, and verify that live sensor readings and predictions are displayed.

The trained machine learning model is included in the `Python/` directory, so model training is not required to run the existing system.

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
