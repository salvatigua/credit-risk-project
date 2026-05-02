import pandas as pd
from sqlalchemy import create_engine
from pathlib import Path

# 1. Configurar conexión a PostgreSQL

# CREDENCIALES
DB_USER = 'admin'
DB_PASSWORD = 'adminpassword'
DB_HOST = 'localhost'
DB_PORT = '5432'
DB_NAME = 'credit_risk'

engine = create_engine(f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}')

# 2. Rutas dinámicas

BASE_DIR = Path(__file__).resolve().parent.parent.parent
RAW_DATA_DIR = BASE_DIR / 'data' / 'raw'

def ingest_csv_to_postgres(csv_filename, table_name):
    """
    Lee un CSV y lo mete a la BD PostgreSQL con SQLAlchemy.
    """
    file_path = RAW_DATA_DIR / csv_filename

    if not file_path.exists():
        print(f"Error: El archivo {csv_filename} no existe en {RAW_DATA_DIR}")
        return
    
    print(f"Leyendo {csv_filename}...")

    encoding = 'ISO-8859-1' if 'description' in csv_filename.lower() else 'utf-8'

    df = pd.read_csv(file_path, encoding=encoding)

    print(f"Inyectando {len(df)} filas en la tabla {table_name}")

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists='replace',
        index=False,
        chunksize=10000
    )
    print(f"Tabla {table_name} cargada con éxito")

if __name__ == "__main__":
    tablas_a_ingestar = {
        'application_train.csv': 'application_train',
        'HomeCredit_columns_description.csv': 'columns_description'
    }
    
    print("Iniciando ingesta de datos...\n")
    for csv_file, table in tablas_a_ingestar.items():
        ingest_csv_to_postgres(csv_file, table)
        
    print("Proceso finalizado.")