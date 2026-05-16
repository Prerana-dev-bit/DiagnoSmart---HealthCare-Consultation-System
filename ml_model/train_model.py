import pandas as pd
import numpy as np
import pickle
import os

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC

# ==========================
# Load Dataset
# ==========================
df = pd.read_csv("ml_model/dataset/Training.csv")
df.dropna(axis=1, inplace=True)

X = df.drop("prognosis", axis=1)
y = df["prognosis"]

# ==========================
# Create symptom index
# ==========================
symptom_index = {}
for index, symptom in enumerate(X.columns):
    symptom_index[symptom] = index

predictions_classes = np.unique(y)

data_dict = {
    "symptom_index": symptom_index,
    "predictions_classes": predictions_classes
}

# ==========================
# Train Models
# ==========================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
nb_model = GaussianNB()
svm_model = SVC(kernel="linear", probability=True)

rf_model.fit(X_train, y_train)
nb_model.fit(X_train, y_train)
svm_model.fit(X_train, y_train)

# ==========================
# Save Models
# ==========================
os.makedirs("model", exist_ok=True)

pickle.dump(rf_model, open("model/rf_model.pkl", "wb"))
pickle.dump(nb_model, open("model/nb_model.pkl", "wb"))

pickle.dump(svm_model, open("model/svm_model.pkl", "wb"))
pickle.dump(data_dict, open("model/data_dict.pkl", "wb"))

print("✅ Models trained and saved successfully!")