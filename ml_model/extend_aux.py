import pandas as pd

new_diseases = [
    {'Disease': 'Asthma', 'Symptom_Description': 'Asthma is a chronic condition that causes wheezing, shortness of breath, chest tightness, and coughing. It is caused by inflammation of the airways.'},
    {'Disease': 'Anemia', 'Symptom_Description': 'Anemia is a condition in which you lack enough healthy red blood cells to carry adequate oxygen to your body\'s tissues.'},
    {'Disease': 'Gastritis', 'Symptom_Description': 'Gastritis is an inflammation of the lining of the stomach. The term gastrit is often used to describe any symptom or sign suggesting inflammation of the stomach lining.'},
    {'Disease': 'Sinusitis', 'Symptom_Description': 'Sinusitis is an inflammation, or swelling, of the tissue lining the sinuses. Normally, sinuses are filled with air. But when sinuses become blocked and filled with fluid, germs can grow and cause an infection.'},
    {'Disease': 'Conjunctivitis', 'Symptom_Description': 'Conjunctivitis, also known as pink eye, is an inflammation of the conjunctiva, the clear membrane that lines the inner surface of the eyelids and sclera.'},
    {'Disease': 'Otitis', 'Symptom_Description': 'Otitis is a term used to describe any inflammation of the ear, although the term is often used specifically for otitis media, an infection of the middle ear.'},
    {'Disease': 'Gout', 'Symptom_Description': 'Gout is a form of inflammatory arthritis characterized by recurrent attacks of a red, tender, hot, and swollen joint.'},
    {'Disease': 'Sciatica', 'Symptom_Description': 'Sciatica refers to pain that radiates along the path of the sciatic nerve, which branches from your lower back through your hips and buttocks and down each leg.'},
    {'Disease': 'Endometriosis', 'Symptom_Description': 'Endometriosis occurs when tissue similar to the lining inside the uterus implants and grows outside of it. This happens in the fallopian tubes, ovaries, the bowel, or the tissue lining the pelvis.'},
    {'Disease': 'Prostatitis', 'Symptom_Description': 'Prostatitis is inflammation of the prostate gland. Prostate inflammation can be caused by a urinary tract infection (UTI) or a sexually transmitted disease (STD). It can also be due to a pelvic injury.'}
]

def append_to_csv(filename, new_rows):
    df = pd.read_csv(f'dataset/{filename}')
    new_df = pd.DataFrame(new_rows)
    df_extended = pd.concat([df, new_df], ignore_index=True)
    df_extended.to_csv(f'dataset/{filename}', index=False)
    print(f'✅ {filename} extended with {len(new_rows)} rows')

# Disease Description
append_to_csv('disease_description.csv', new_diseases)

# Disease Medicine
medicine_rows = []
for d in new_diseases:
    disease = d['Disease']
    medicine_rows.extend([
        {'Disease': disease, 'generic_name': 'Bronchodilator', 'brand_name': 'Ventolin', 'description': disease, 'price': 250.00, 'stock': 200},
        {'Disease': disease, 'generic_name': 'Iron Supplement', 'brand_name': 'Fer-In-Sol', 'description': disease, 'price': 150.00, 'stock': 300},
        {'Disease': disease, 'generic_name': 'Antacid', 'brand_name': 'Ranitidine', 'description': disease, 'price': 100.00, 'stock': 400}
    ])
append_to_csv('disease_medicine.csv', medicine_rows)

# Disease Precaution
precaution_rows = []
for d in new_diseases:
    disease = d['Disease']
    precaution_rows.append({'Disease': disease, 'Symptom_precaution_0': 'avoid triggers', 'Symptom_precaution_1': 'regular medication', 'Symptom_precaution_2': 'consult doctor', 'Symptom_precaution_3': 'rest'})
append_to_csv('disease_precaution.csv', precaution_rows)

print('✅ All aux CSVs extended with 10 new diseases (descriptions, medicines, precautions). Symptom_severity unchanged.')

