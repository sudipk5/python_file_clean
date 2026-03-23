import pandas as pd
import numpy as np
import json
import glob
import os
import re
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def process_file(file_path):
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                return data
            try:
                # Attempt to parse as standard JSON array or object
                parsed = json.loads(content)
                if isinstance(parsed, list):
                    data.extend(parsed)
                elif isinstance(parsed, dict):
                    data.append(parsed)
            except json.JSONDecodeError:
                # Fallback to JSONL format
                for line in content.split('\n'):
                    line = line.strip()
                    if line:
                        try:
                            data.append(json.loads(line))
                        except json.JSONDecodeError:
                            continue
    except Exception as e:
        logging.error(f"Error reading {file_path}: {e}")
    return data

def load_all_json(directory):
    all_data = []
    search_pattern = os.path.join(directory, '*.json')
    files = glob.glob(search_pattern)
    logging.info(f"Found {len(files)} JSON files in '{directory}'")
    
    for file_path in files:
        logging.info(f"Loading {os.path.basename(file_path)}...")
        file_data = process_file(file_path)
        all_data.extend(file_data)
        
    return all_data

def clean_and_transform(df):
    if df.empty:
        return df

    # Standardize column names (lowercase, no spaces)
    df.columns = [str(col).strip().lower().replace(' ', '_') for col in df.columns]
    
    # Dynamically map columns
    mapping_dict = {}
    assigned = set()
    
    for col in df.columns:
        if 'category' in col and 'Category' not in assigned:
            mapping_dict[col] = 'Category'
            assigned.add('Category')
        elif ('name' in col or 'title' in col) and 'Name' not in assigned:
            mapping_dict[col] = 'Name'
            assigned.add('Name')
        elif ('price' in col or 'hammer' in col) and 'Price' not in assigned:
            mapping_dict[col] = 'Price'
            assigned.add('Price')
        elif 'material' in col and 'Material' not in assigned:
            mapping_dict[col] = 'Material'
            assigned.add('Material')
        elif 'type' in col and 'Type' not in assigned:
            mapping_dict[col] = 'Type'
            assigned.add('Type')
            
    df.rename(columns=mapping_dict, inplace=True)
    
    # Ensure expected columns exist
    target_cols = ['Category', 'Name', 'Price', 'Material', 'Type']
    for col in target_cols:
        if col not in df.columns:
            df[col] = np.nan
            
    df = df[target_cols].copy()
    
    # Remove duplicates and completely empty rows
    df.dropna(how='all', inplace=True)
    df.drop_duplicates(inplace=True)
    
    # Normalize text fields
    text_cols = ['Category', 'Name', 'Material', 'Type']
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip().str.title()
        df[col] = df[col].replace({'Nan': 'Unknown', 'None': 'Unknown', '': 'Unknown'})
        
    # Extract and clean price
    def clean_price(val):
        if pd.isna(val) or val is None or str(val).strip() == 'Unknown':
            return np.nan
        val_str = str(val).replace(',', '')
        match = re.search(r'-?\d+\.?\d*', val_str)
        if match:
            return float(match.group())
        return np.nan
        
    df['Price'] = df['Price'].apply(clean_price)
    
    median_price = df['Price'].median()
    fallback_price = median_price if not np.isnan(median_price) else 0.0
    df['Price'] = df['Price'].fillna(fallback_price)
    
    # Material classification
    def classify_material(val):
        if pd.isna(val) or val == 'Unknown':
            return 'Unknown'
        val_str = str(val).lower()
        if 'gold' in val_str: return 'Gold'
        if 'silver' in val_str: return 'Silver'
        if 'iron' in val_str: return 'Iron'
        if 'wood' in val_str: return 'Wood'
        if val_str.strip() in ['nan', 'none', 'null', 'unknown', '']: return 'Unknown'
        return 'Other'
        
    df['Material_Type'] = df['Material'].apply(classify_material)
    
    return df

def main():
    directory = os.path.dirname(os.path.abspath(__file__))
    logging.info("Starting data processing pipeline...")
    
    raw_data = load_all_json(directory)
    if not raw_data:
        logging.warning("No data loaded. Exiting.")
        return
        
    logging.info(f"Loaded {len(raw_data)} total records. Flattening nested data...")
    df = pd.json_normalize(raw_data)
    
    logging.info("Cleaning and transforming data...")
    clean_df = clean_and_transform(df)
    
    output_file = 'clean_data.xlsx'
    try:
        clean_df.to_excel(output_file, index=False, engine='openpyxl')
        logging.info(f"Successfully saved {len(clean_df)} records to {output_file}")
    except Exception as e:
        logging.error(f"Failed to save Excel file: {e}")
        
if __name__ == "__main__":
    main()
