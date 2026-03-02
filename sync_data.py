import pandas as pd
import json
import os
import sys
import numpy as np

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def update_dashboard():
    file_path = r'c:\Users\nesto\OneDrive - Universidad de la Sabana\Universidad\2026-1\Cadenas de Suministro\DashBoard\CASO 1 - DATASET PEDIDOS MONTAÑA DORADA (1).xlsx'
    
    if not os.path.exists(file_path):
        print(f"Error: No se encontró el archivo en {file_path}")
        return

    try:
        df = pd.read_excel(file_path, sheet_name='DATASET', skiprows=9)
        # Ensure only data rows (where Número de Pedido is numeric)
        df['Número de Pedido'] = pd.to_numeric(df['Número de Pedido'], errors='coerce')
        df = df.dropna(subset=['Número de Pedido'])
        # Also ignore rows containing 'Total' in the Fecha column
        df = df[~df['Fecha'].astype(str).str.contains('Total', case=False, na=False)]
    except Exception as e:
        print(f"Error al leer el Excel: {str(e)}")
        return

    df = df.dropna(how='all')
    
    # List of columns we want to extract
    cols = [
        'Fecha', 'Número de Pedido', 'Estado del Pedido', 'Tiempo de Entrega (días)',
        'Cantidad Pedida (unidades)', 'Cantidad Devuelta (unidades)', 'Costo Total (COP)',
        'Proveedor', 'Ubicación', 'Fecha Comprometida', 'Fecha Real de Entrega',
        'Costo de Transporte (COP)', 'Retraso'
    ]
    
    available_cols = [c for c in cols if c in df.columns]
    raw_data = df[available_cols].copy()
    
    # Dates to strings
    for col in raw_data.columns:
        if ('Fecha' in col) and ('días' not in col.lower()):
            raw_data[col] = pd.to_datetime(raw_data[col], errors='coerce').dt.strftime('%Y-%m-%d')
    
    # Numeric conversion, safely handling NaNs for JSON
    numeric_cols = [
        'Tiempo de Entrega (días)', 'Cantidad Pedida (unidades)', 'Cantidad Devuelta (unidades)',
        'Costo Total (COP)', 'Costo de Transporte (COP)', 'Retraso'
    ]
    for col in numeric_cols:
        if col in raw_data.columns:
            raw_data[col] = pd.to_numeric(raw_data[col], errors='coerce')

    # Convert DataFrame to records, replacing NaN with None for valid JSON
    data_list = raw_data.replace({np.nan: None}).to_dict(orient='records')
    
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.js')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("const raw_data = ")
        JSON_DATA = json.dumps(data_list, ensure_ascii=False, indent=2)
        f.write(JSON_DATA)
        f.write(";")
    
    print(f"Dashboard data successfully synchronized.")

if __name__ == "__main__":
    update_dashboard()
