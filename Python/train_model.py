
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    ConfusionMatrixDisplay
)

# Load dataset
from pathlib import Path

DATASET_PATH = Path(__file__).resolve().parent.parent / "Dataset" / "sensor_data.csv"
data = pd.read_csv(DATASET_PATH)

features = [
    "ax", "ay", "az",
    "gx", "gy", "gz",
    "vibration", "sound"
]

X = data[features]
y = data["label"]

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Create and train Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nMODEL TRAINING COMPLETED")
print("------------------------")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=[
        "NORMAL",
        "VIBRATION",
        "SOUND",
        "MOVEMENT"
    ]
))

# Save trained model
joblib.dump(model, "predictive_maintenance_model.pkl")
print("Model saved successfully!")

# Generate confusion matrix
ConfusionMatrixDisplay.from_predictions(
    y_test,
    predictions,
    display_labels=[
        "Normal",
        "Vibration",
        "Sound",
        "Movement"
    ],
    cmap="Blues"
)

plt.title("Random Forest Confusion Matrix")
plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=300)
plt.show()

print("Confusion matrix saved!")
