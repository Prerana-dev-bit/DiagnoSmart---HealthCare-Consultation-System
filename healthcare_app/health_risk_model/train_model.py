import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os

# Load synthetic data
csv_path = 'synthetic_health_data.csv'
df = pd.read_csv(csv_path)
print(f"Loaded {len(df)} samples")

# Encode target variable 'Health Condition'
label_encoder = LabelEncoder()
df['Health Condition Encoded'] = label_encoder.fit_transform(df['Health Condition'])
print("Label classes:", dict(zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_))))

# Features and target
feature_cols = ['Age', 'BMI', 'Blood Pressure', 'Heart Rate', 'Blood Sugar', 'Cholesterol']
X = df[feature_cols]
y = df['Health Condition Encoded']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
print("Training RandomForest...")
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy:.3f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=label_encoder.classes_))

# Save model and encoder
model_path = 'healthcare_app/health_risk_model/health_model.pkl'
encoder_path = 'healthcare_app/health_risk_model/label_encoder.pkl'

os.makedirs(os.path.dirname(model_path), exist_ok=True)

with open(model_path, 'wb') as f:
    pickle.dump(model, f)
with open(encoder_path, 'wb') as f:
    pickle.dump(label_encoder, f)

print(f"✅ Model saved: {model_path}")
print(f"✅ Encoder saved: {encoder_path}")
print("Training complete!")

