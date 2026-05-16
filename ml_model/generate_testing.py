import pandas as pd
import numpy as np

# Load Testing
df_test = pd.read_csv('ml_model/dataset/Testing.csv')
df_severity = pd.read_csv('ml_model/dataset/symptom_severity.csv')
symptom_cols = df_test.columns[:-1]
df_severity.set_index('Symptom', inplace=True)
low_severity_symptoms = df_severity[df_severity['Symptom_severity'] <= 3].index.tolist()

def generate_new_rows(group, n_new=25):
    new_rows = []
    for _, row in group.sample(n=min(20, len(group)), replace=True).iterrows():
        for _ in range(n_new // len(group.sample(min(5, len(group)))) + 1):
            new_row = row.copy()
            candidates = [s for s in low_severity_symptoms if s in symptom_cols and new_row[s] == 0]
            n_flip = np.random.randint(2, 6)
            flip_symptoms = np.random.choice(candidates, min(n_flip, len(candidates)), replace=False)
            for sym in flip_symptoms:
                new_row[sym] = 1
            new_rows.append(new_row)
    return pd.DataFrame(new_rows)

grouped = df_test.groupby('prognosis')
new_test_data = pd.concat([generate_new_rows(group) for name, group in grouped])
new_test_data = new_test_data.sample(1000)

df_extended_test = pd.concat([df_test, new_test_data], ignore_index=True)
df_extended_test.to_csv('ml_model/dataset/Testing.csv', index=False)
print(f'✅ Testing.csv extended to {len(df_extended_test)} rows (+1000)')
