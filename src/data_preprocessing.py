"""
Pipeline de preprocesamiento — Safe-AI (Prototipo con datos sintéticos)
=======================================================================
Carga las consultas sintéticas desde SQLite, deriva la etiqueta binaria
`hubo_interaccion` a partir de la tabla de reglas de interacciones, extrae
indicadores de grupos farmacológicos y guarda `data/processed/datos_limpios.csv`.

Nota metodológica: la etiqueta `hubo_interaccion` reproduce exactamente lo que
ya calcula de forma determinista el motor de reglas (`ClinicalEngine`). Por ello,
el modelo ML entrenado con este dataset actúa solo como estimador auxiliar sobre
el perfil del paciente en datos sintéticos, no como sustituto del motor de reglas.

El preprocesador se serializa integrado dentro del pipeline unificado
`prototype/models/pipeline_riesgo.pkl` durante `src/train_model.py` (sin `.pkl`
duplicados).

Autor: Safe-AI
"""

import logging
import sqlite3
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "hospital.db"
OUTPUT_CSV = BASE_DIR / "data" / "processed" / "datos_limpios.csv"

MIN_AGE, MAX_AGE = 0, 110

# Características demográficas y de grupos farmacológicos
NUM_FEATURES = ["edad", "num_medicamentos"]
CAT_FEATURES = ["genero", "condiciones_previas", "especialidad"]
PASSTHROUGH_FEATURES = [
    "tiene_anticoagulante",
    "tiene_aine",
    "tiene_cardiovascular",
    "tiene_psicofarmaco",
    "es_polifarmacia",
    "hiper_polifarmacia",
    "es_mayor_65",
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# 1. Carga de datos con grupos farmacológicos
# ---------------------------------------------------------------------------
def cargar_datos(db_path: Path) -> pd.DataFrame:
    """Extrae consultas sintéticas con variables del paciente e indicadores farmacológicos."""
    if not db_path.exists():
        raise FileNotFoundError(f"No se encontró la base de datos en {db_path}")

    query_base = """
        SELECT
            c.id_consulta, p.edad, p.genero, p.condiciones_previas,
            m.especialidad, c.fecha,
            COUNT(r.id_medicamento) AS num_medicamentos,
            MAX(CASE WHEN LOWER(med.principio_activo) LIKE '%warfarina%'
                       OR LOWER(med.principio_activo) LIKE '%sintrom%'
                       OR LOWER(med.principio_activo) LIKE '%acenocumarol%'
                       OR LOWER(med.principio_activo) LIKE '%aspirina%'
                       OR LOWER(med.principio_activo) LIKE '%clopidogrel%'
                       OR LOWER(med.principio_activo) LIKE '%apixabán%'
                       OR LOWER(med.principio_activo) LIKE '%rivaroxabán%'
                     THEN 1 ELSE 0 END) AS tiene_anticoagulante,
            MAX(CASE WHEN LOWER(med.principio_activo) LIKE '%ibuprofeno%'
                       OR LOWER(med.principio_activo) LIKE '%naproxeno%'
                       OR LOWER(med.principio_activo) LIKE '%diclofenaco%'
                       OR LOWER(med.principio_activo) LIKE '%ketorolaco%'
                       OR LOWER(med.principio_activo) LIKE '%celecoxib%'
                     THEN 1 ELSE 0 END) AS tiene_aine,
            MAX(CASE WHEN LOWER(med.principio_activo) LIKE '%lisinopril%'
                       OR LOWER(med.principio_activo) LIKE '%enalapril%'
                       OR LOWER(med.principio_activo) LIKE '%ramipril%'
                       OR LOWER(med.principio_activo) LIKE '%espironolactona%'
                       OR LOWER(med.principio_activo) LIKE '%furosemida%'
                       OR LOWER(med.principio_activo) LIKE '%amiodarona%'
                       OR LOWER(med.principio_activo) LIKE '%digoxina%'
                     THEN 1 ELSE 0 END) AS tiene_cardiovascular,
            MAX(CASE WHEN LOWER(med.principio_activo) LIKE '%sertralina%'
                       OR LOWER(med.principio_activo) LIKE '%fluoxetina%'
                       OR LOWER(med.principio_activo) LIKE '%escitalopram%'
                       OR LOWER(med.principio_activo) LIKE '%tramadol%'
                       OR LOWER(med.principio_activo) LIKE '%lorazepam%'
                       OR LOWER(med.principio_activo) LIKE '%diazepam%'
                     THEN 1 ELSE 0 END) AS tiene_psicofarmaco
        FROM Consultas c
        JOIN Pacientes p ON c.id_paciente = p.id_paciente
        JOIN Medicos m ON c.id_medico = m.id_medico
        LEFT JOIN Recetas r ON c.id_consulta = r.id_consulta
        LEFT JOIN Medicamentos med ON r.id_medicamento = med.id_medicamento
        GROUP BY c.id_consulta
    """

    query_peligrosas = """
        SELECT DISTINCT c.id_consulta
        FROM Consultas c
        JOIN Recetas r1 ON c.id_consulta = r1.id_consulta
        JOIN Recetas r2 ON c.id_consulta = r2.id_consulta AND r1.id_receta < r2.id_receta
        JOIN Interacciones i
          ON (r1.id_medicamento = i.id_medicamento_1 AND r2.id_medicamento = i.id_medicamento_2)
          OR (r1.id_medicamento = i.id_medicamento_2 AND r2.id_medicamento = i.id_medicamento_1)
    """

    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql(query_base, conn)
        df_peligrosas = pd.read_sql(query_peligrosas, conn)

    df_peligrosas["hubo_interaccion"] = 1
    df = df.merge(df_peligrosas, on="id_consulta", how="left")
    df["hubo_interaccion"] = df["hubo_interaccion"].fillna(0).astype(int)

    logger.info("Datos sintéticos cargados: %s filas, %s columnas", *df.shape)
    return df


# ---------------------------------------------------------------------------
# 2. Limpieza de datos
# ---------------------------------------------------------------------------
def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["condiciones_previas"] = df["condiciones_previas"].fillna("Ninguna")
    df = df.dropna()
    df = df.drop_duplicates(subset="id_consulta")

    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df = df.dropna(subset=["fecha"])

    for col in ("genero", "especialidad", "condiciones_previas"):
        df[col] = df[col].astype(str).str.lower().str.strip()

    antes = len(df)
    df = df[(df["edad"] >= MIN_AGE) & (df["edad"] <= MAX_AGE)]
    logger.info("Filas filtradas por edad válida: %d", antes - len(df))

    return df


# ---------------------------------------------------------------------------
# 3. Feature engineering
# ---------------------------------------------------------------------------
def generar_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["es_polifarmacia"] = (df["num_medicamentos"] >= 3).astype(int)
    df["hiper_polifarmacia"] = (df["num_medicamentos"] >= 5).astype(int)
    df["es_mayor_65"] = (df["edad"] >= 65).astype(int)
    return df


# ---------------------------------------------------------------------------
# 4. Pipeline de transformación
# ---------------------------------------------------------------------------
def construir_preprocesador() -> ColumnTransformer:
    num_transformer = Pipeline(steps=[("scaler", StandardScaler())])
    cat_transformer = Pipeline(
        steps=[("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]
    )

    return ColumnTransformer(
        transformers=[
            ("num", num_transformer, NUM_FEATURES),
            ("cat", cat_transformer, CAT_FEATURES),
            ("pass", "passthrough", PASSTHROUGH_FEATURES),
        ]
    )


# ---------------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------------
def main() -> None:
    df = cargar_datos(DB_PATH)
    df = limpiar_datos(df)
    df = generar_features(df)

    y = df["hubo_interaccion"]
    logger.info("Balance de clases (target derivado de reglas): %s positivos (%.2f%%)", y.sum(), (y.mean() * 100))

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_CSV, index=False)
    logger.info("Preprocesamiento finalizado con éxito en %s", OUTPUT_CSV)


if __name__ == "__main__":
    main()
