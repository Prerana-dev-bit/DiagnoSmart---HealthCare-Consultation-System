#!/usr/bin/env python
"""
Script to import medicines from CSV file into Django database.
"""
import os
import sys
import csv

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'healthcare_project.settings')

import django
django.setup()

from healthcare_app.models import Medicine

def import_medicines():
    csv_file_path = os.path.join('ml_model', 'dataset', 'disease_medicine.csv')
    imported_count = 0
    
    with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        for row in reader:
            generic_name = row.get('generic_name', '').strip()
            brand_name = row.get('brand_name', '').strip()
            description = row.get('description', '').strip()
            price = row.get('price', '0').strip()
            stock = row.get('stock', '0').strip()
            
            if not generic_name:
                continue
            
            try:
                price_val = float(price) if price else 0.0
                stock_val = int(stock) if stock else 0
                
                medicine, created = Medicine.objects.update_or_create(
                    generic_name=generic_name,
                    brand_name=brand_name,
                    defaults={
                        'description': description,
                        'price': price_val,
                        'stock': stock_val,
                    }
                )
                if created:
                    imported_count += 1
            except Exception as e:
                print(f'Error importing {generic_name}: {e}')
    
    print(f'Imported {imported_count} medicines successfully!')

if __name__ == '__main__':
    import_medicines()
