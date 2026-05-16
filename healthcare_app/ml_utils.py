import os
import pickle
import numpy as np
import statistics
import warnings
import pandas as pd

warnings.filterwarnings("ignore")

# ------------------ LOAD MODELS ------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

rf_model = pickle.load(open(os.path.join(BASE_DIR, "..", "ml_model", "model", "rf_model.pkl"), "rb"))
nb_model = pickle.load(open(os.path.join(BASE_DIR, "..", "ml_model", "model", "nb_model.pkl"), "rb"))
svm_model = pickle.load(open(os.path.join(BASE_DIR, "..", "ml_model", "model", "svm_model.pkl"), "rb"))
data_dict = pickle.load(open(os.path.join(BASE_DIR, "..", "ml_model", "model", "data_dict.pkl"), "rb"))

# ------------------ DEFAULTS ------------------
DEFAULT_DESCRIPTION = "No description available"
DEFAULT_PRECAUTIONS = ["Consult doctor"]
DEFAULT_MEDICINES = ["General medication"]

# ------------------ UTIL ------------------
def normalize_disease_name(disease):
    if pd.isna(disease):
        return None
    return str(disease).strip().lower().replace(' ', '_').replace('(', '').replace(')', '').replace('-', '_')

def load_and_normalize_df(csv_path, disease_col='Disease'):
    df = pd.read_csv(csv_path)
    df['normalized_disease'] = df[disease_col].apply(normalize_disease_name)
    return df

desc_df = load_and_normalize_df(os.path.join(BASE_DIR, "..", "ml_model", "dataset", "disease_description.csv"))
precaution_df = load_and_normalize_df(os.path.join(BASE_DIR, "..", "ml_model", "dataset", "disease_precaution.csv"))
medicine_df = load_and_normalize_df(os.path.join(BASE_DIR, "..", "ml_model", "dataset", "disease_medicine.csv"))

# ------------------ DANGEROUS DISEASES ------------------
DANGEROUS_DISEASES = {
    "aids",
    "paralysis",
    "paralysis (brain hemorrhage)",
    "paralysis(brain hemorrhage)",
    "paralysis (brain stroke)",
    "cancer",
    "tuberculosis"
}

# ------------------ MAIN PREDICT FUNCTION ------------------
def predict_disease(symptoms_list):

    # clean input
    symptom_list = [
        s.strip().lower().replace(" ", "_")
        for s in symptoms_list if s and str(s).strip()
    ]

    # feature vector
    input_data = np.zeros(len(data_dict["symptom_index"]))

    matched_symptoms = []
    for symptom in symptom_list:
        idx = data_dict["symptom_index"].get(symptom)
        if idx is not None:
            input_data[idx] = 1
            matched_symptoms.append(symptom)

    matched_symptoms_unique = list(dict.fromkeys(matched_symptoms))

    # ---------------- FIX 1: STRICT VALIDATION ----------------
    if len(matched_symptoms_unique) < 2:
        return {
            "disease": "Insufficient Symptoms",
            "description": DEFAULT_DESCRIPTION,
            "precautions": DEFAULT_PRECAUTIONS,
            "medicines": DEFAULT_MEDICINES,
            "top_diseases": [{"disease": "Insufficient Symptoms", "confidence": "N/A"}],
            "explanation": "Please enter at least 2 valid symptoms."
        }

    input_data = input_data.reshape(1, -1)

    # ---------------- MODEL PREDICTIONS ----------------
    rf_pred = rf_model.predict(input_data)[0]
    nb_pred = nb_model.predict(input_data)[0]
    svm_pred = svm_model.predict(input_data)[0]

    try:
        final_pred = statistics.mode([rf_pred, nb_pred, svm_pred])
    except:
        final_pred = rf_pred

    # ---------------- PROBABILITY FUSION ----------------
    rf_proba = dict(zip(rf_model.classes_, rf_model.predict_proba(input_data)[0]))
    nb_proba = dict(zip(nb_model.classes_, nb_model.predict_proba(input_data)[0]))
    svm_proba = dict(zip(svm_model.classes_, svm_model.predict_proba(input_data)[0]))

    all_classes = rf_model.classes_

    avg_proba = {}
    for cls in all_classes:
        avg_proba[cls] = (
            rf_proba.get(cls, 0) +
            nb_proba.get(cls, 0) +
            svm_proba.get(cls, 0)
        ) / 3

    # ---------------- TOP 3 ----------------
    top_3 = sorted(avg_proba.items(), key=lambda x: x[1], reverse=True)[:3]
    top_diseases = [
        {"disease": d, "confidence": f"{p*100:.1f}%"}
        for d, p in top_3
    ]

    final_pred = top_diseases[0]["disease"]

    # ---------------- FIX 2: SAFE GUARD ----------------
    if final_pred.lower() in DANGEROUS_DISEASES and len(matched_symptoms_unique) < 3:
        final_pred = "Need Clinical Evaluation"
        top_diseases = [{"disease": final_pred, "confidence": "N/A"}]

    # ---------------- EXPLANATION ----------------
    explanation = f"Based on symptoms ({', '.join(matched_symptoms_unique[:3])}), prediction is {final_pred}."

    # ---------------- DETAILS ----------------
    norm_disease = normalize_disease_name(final_pred)

    desc_match = desc_df[desc_df['normalized_disease'] == norm_disease]
    description = desc_match['Symptom_Description'].iloc[0] if len(desc_match) > 0 else DEFAULT_DESCRIPTION

    prec_match = precaution_df[precaution_df['normalized_disease'] == norm_disease]
    precautions = prec_match.iloc[:, 1:].values.flatten().tolist()
    precautions = [p for p in precautions if pd.notna(p)] or DEFAULT_PRECAUTIONS

    med_match = medicine_df[medicine_df['normalized_disease'] == norm_disease]
    medicines = med_match['generic_name'].tolist()
    medicines = [m for m in medicines if pd.notna(m)] or DEFAULT_MEDICINES

    return {
        "disease": final_pred,
        "description": description,
        "precautions": precautions,
        "medicines": medicines,
        "top_diseases": top_diseases,
        "explanation": explanation
    }