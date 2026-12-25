#include <Wire.h>
#include <math.h>

// ---------------- PIN CONFIGURATION ----------------
#define MPU_ADDR       0x68
#define VIBRATION_PIN  27
#define SOUND_PIN      26

#define GREEN_LED      18
#define YELLOW_LED     19
#define RED_LED        23

#define BUZZER_PIN     25

// ---------------- BUZZER PWM ----------------
#define PWM_CHANNEL     0
#define TONE_FREQ       2000
#define PWM_RESOLUTION  8

// Low-trigger buzzer: LOW = vibration detected
// Change to HIGH if your vibration sensor behaves oppositely.
const int VIBRATION_ACTIVE_LEVEL = HIGH;

// Sound sensor: confirmed LOW = sound detected
const int SOUND_ACTIVE_LEVEL = LOW;

// ---------------- THRESHOLDS ----------------
const float YELLOW_GYRO_THRESHOLD = 15.0;
const float RED_GYRO_THRESHOLD = 50.0;

const float YELLOW_ACCEL_CHANGE = 0.12;
const float RED_ACCEL_CHANGE = 0.35;

// ---------------- SENSOR VARIABLES ----------------
int16_t axRaw, ayRaw, azRaw;
int16_t gxRaw, gyRaw, gzRaw;

float ax, ay, az;
float gx, gy, gz;

float gyroMagnitude;
float accelMagnitude;
float accelChange;

unsigned long previousPrint = 0;
unsigned long previousBeep = 0;

bool beepState = false;

// ---------------- MPU REGISTER FUNCTIONS ----------------

void writeMPU(byte reg, byte value) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

bool readMPU() {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);

  if (Wire.endTransmission(false) != 0) {
    return false;
  }

  if (Wire.requestFrom(MPU_ADDR, 14) != 14) {
    return false;
  }

  axRaw = (Wire.read() << 8) | Wire.read();
  ayRaw = (Wire.read() << 8) | Wire.read();
  azRaw = (Wire.read() << 8) | Wire.read();

  Wire.read(); 
  Wire.read(); // Temperature registers ignored

  gxRaw = (Wire.read() << 8) | Wire.read();
  gyRaw = (Wire.read() << 8) | Wire.read();
  gzRaw = (Wire.read() << 8) | Wire.read();

  ax = axRaw / 16384.0;
  ay = ayRaw / 16384.0;
  az = azRaw / 16384.0;

  gx = gxRaw / 131.0;
  gy = gyRaw / 131.0;
  gz = gzRaw / 131.0;

  return true;
}

// ---------------- SETUP ----------------
int mlPrediction = 0;
void setup() {
  Serial.begin(115200);

  Wire.begin(21, 22);

  pinMode(VIBRATION_PIN, INPUT);
  pinMode(SOUND_PIN, INPUT);

  pinMode(GREEN_LED, OUTPUT);
  pinMode(YELLOW_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);

  digitalWrite(GREEN_LED, LOW);
  digitalWrite(YELLOW_LED, LOW);
  digitalWrite(RED_LED, LOW);

  // Initialize low-trigger buzzer PWM
  ledcAttachChannel(
    BUZZER_PIN,
    TONE_FREQ,
    PWM_RESOLUTION,
    PWM_CHANNEL
  );

  ledcWriteChannel(PWM_CHANNEL, 255); // OFF

  // Wake up MPU-compatible sensor
  writeMPU(0x6B, 0x00);

  delay(500);

  Serial.println("Predictive Maintenance Monitoring Started");
}

// ---------------- MAIN LOOP ----------------

void loop() {
    // Receive ML prediction from Python
  while (Serial.available() > 0) {
    char incoming = Serial.read();

    if (incoming >= '0' && incoming <= '4') {
      mlPrediction = incoming - '0';
    }
  }

  if (!readMPU()) {
    Serial.println("MPU communication error!");
    digitalWrite(GREEN_LED, LOW);
    digitalWrite(YELLOW_LED, LOW);
    digitalWrite(RED_LED, HIGH);
    ledcWriteChannel(PWM_CHANNEL, 255);
    delay(500);
    return;
  }

  int vibrationValue = digitalRead(VIBRATION_PIN);
  int soundValue = digitalRead(SOUND_PIN);

  bool vibrationDetected =
    (vibrationValue == VIBRATION_ACTIVE_LEVEL);

  bool soundDetected =
    (soundValue == SOUND_ACTIVE_LEVEL);

  // Calculate sensor magnitudes
  gyroMagnitude = sqrt(gx * gx + gy * gy + gz * gz);

  accelMagnitude = sqrt(ax * ax + ay * ay + az * az);

  accelChange = fabs(accelMagnitude - 1.0);

  // ---------------- ALERT CLASSIFICATION ----------------

  // ML-based alert classification
  int alertLevel = 0;

  if (mlPrediction == 3) {
    alertLevel = 2;  // Movement: Critical
  }
  else if (mlPrediction == 1 || mlPrediction == 2) {
    alertLevel = 1;  // Vibration or Sound: Warning
  }
  else {
    alertLevel = 0;  // Normal
  }

  // ---------------- LED CONTROL ----------------

  digitalWrite(GREEN_LED, alertLevel == 0 ? HIGH : LOW);
  digitalWrite(YELLOW_LED, alertLevel == 1 ? HIGH : LOW);
  digitalWrite(RED_LED, alertLevel == 2 ? HIGH : LOW);

  // ---------------- BUZZER CONTROL ----------------

  if (alertLevel == 2) {
    // Continuous critical alert tone
    ledcWriteChannel(PWM_CHANNEL, 127);
  }
  else if (alertLevel == 1) {
    // Intermittent warning tone
    if (millis() - previousBeep >= 500) {
      previousBeep = millis();
      beepState = !beepState;

      ledcWriteChannel(
        PWM_CHANNEL,
        beepState ? 127 : 255
      );
    }
  }
  else {
    // Buzzer OFF
    ledcWriteChannel(PWM_CHANNEL, 255);
    beepState = false;
  }

  // ---------------- SERIAL MONITOR ----------------

  if (millis() - previousPrint >= 500) {
    previousPrint = millis();

    Serial.println("----------------------------");

    Serial.print("Vibration: ");
    Serial.println(vibrationDetected ? "Detected" : "Normal");

    Serial.print("Sound: ");
    Serial.println(soundDetected ? "Detected" : "Normal");

    Serial.print("Acceleration (g): ");
    Serial.print(ax, 2);
    Serial.print(", ");
    Serial.print(ay, 2);
    Serial.print(", ");
    Serial.println(az, 2);

    Serial.print("Gyroscope magnitude: ");
    Serial.print(gyroMagnitude, 2);
    Serial.println(" degrees/sec");

    Serial.print("Acceleration change: ");
    Serial.println(accelChange, 2);

    Serial.print("Alert level: ");

    if (alertLevel == 0) {
      Serial.println("NORMAL");
    }
    else if (alertLevel == 1) {
      Serial.println("WARNING");
    }
    else {
      Serial.println("CRITICAL");
    }
  }
  // Send sensor data to Python for ML prediction
  Serial.print(ax, 4); Serial.print(",");
  Serial.print(ay, 4); Serial.print(",");
  Serial.print(az, 4); Serial.print(",");
  Serial.print(gx, 4); Serial.print(",");
  Serial.print(gy, 4); Serial.print(",");
  Serial.print(gz, 4); Serial.print(",");
  Serial.print(vibrationValue); Serial.print(",");
  Serial.println(soundValue);
  delay(50);
}