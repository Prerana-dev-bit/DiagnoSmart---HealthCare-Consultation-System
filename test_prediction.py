import sys
import os

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'healthcare_project.settings')

import django
django.setup()

from healthcare_app.ml_utils import predict_disease

# Test the predict_disease function
symptoms = ["fever", "cough"]
result = predict_disease(symptoms)

print("Prediction Result:")
print(f"Disease: {result['disease']}")
print(f"Description: {result['description']}")
print(f"Precautions: {result['precautions']}")
print(f"Medicines: {result['medicines']}")

