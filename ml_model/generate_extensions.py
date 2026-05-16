import pandas as pd
import numpy as np
import os

# Load data
df_train = pd.read_csv('ml_model/dataset/Training.csv')
df_severity = pd.read_csv('ml_model/dataset/symptom_severity.csv')
symptom_cols = df_train.columns[:-1]  # all except prognosis
df_severity.set_index('Symptom', inplace=True)

low_severity_symptoms = df_severity[df_severity['Symptom_severity'] <= 3].index.tolist()

def generate_new_rows(group, n_new=75):
    new_rows = []
    for _, row in group.sample(n=min(50, len(group)), replace=True).iterrows():  # sample base rows
        for _ in range(n_new // len(group.sample(min(10, len(group)))) + 1):
            new_row = row.copy()
            # Flip 3-10 low-severity symptoms 0->1
            candidates = [s for s in low_severity_symptoms if s in symptom_cols and new_row[s] == 0]
            n_flip = np.random.randint(3, 11)
            flip_symptoms = np.random.choice(candidates, min(n_flip, len(candidates)), replace=False)
            for sym in flip_symptoms:
                new_row[sym] = 1
            new_rows.append(new_row)
    return pd.DataFrame(new_rows)

# Group by prognosis
grouped = df_train.groupby('prognosis')

new_data = pd.concat([generate_new_rows(group) for name, group in grouped])
new_data = new_data.sample(3000)  # exactly 3000

# Append to original
df_extended = pd.concat([df_train, new_data], ignore_index=True)
df_extended.to_csv('ml_model/dataset/Training.csv', index=False)
print(f'✅ Training.csv extended to {len(df_extended)} rows (+3000)')

# Step 4: Validation.csv from original backup (20% random)
df_backup = pd.read_csv('ml_model/dataset/backups/Training.csv')
val_df = df_backup.sample(frac=0.2, random_state=42)
val_df.to_csv('ml_model/dataset/Validation.csv', index=False)
print(f'✅ Validation.csv created with {len(val_df)} rows')
