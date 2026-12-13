"""
Entrenamiento y Validación del Modelo Auxiliar de Riesgo — Safe-AI
==================================================================
Prototipo con datos sintéticos.

Compara tres clasificadores (Regresión Logística, Random Forest y
HistGradientBoosting) sobre la cohorte sintética preprocesada y serializa un
único pipeline unificado (`RandomForestClassifier` + preprocesador) en
`prototype/models/pipeline_riesgo.pkl`, junto con sus importancias de variables
en `prototype/models/explicabilidad.json`.

Nota metodológica: la etiqueta `hubo_interaccion` se deriva de la misma tabla de
interacciones que evalúa de forma determinista el motor de reglas. Por tanto,
este modelo actúa únicamente como estimador auxiliar del perfil del paciente
sobre datos sintéticos, y no sustituye al motor determinista de reglas.

Autor: Safe-AI
"""

import json
import logging
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline

from src.data_preprocessing import (
    CAT_FEATURES,
    NUM_FEATURES,
    PASSTHROUGH_FEATURES,
    construir_preprocesador,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

PROCESSED_CSV = BASE_DIR / "data" / "processed" / "datos_limpios.csv"
PIPELINE_OUTPUT_PKL = BASE_DIR / "prototype" / "models" / "pipeline_riesgo.pkl"
EXPLAIN_OUTPUT_JSON = BASE_DIR / "prototype" / "models" / "explicabilidad.json"

RANDOM_STATE = 42
TEST_SIZE = 0.2


def main():
    logger.info("Cargando dataset sintético preprocesado...")
    df = pd.read_csv(PROCESSED_CSV)

    feature_cols = NUM_FEATURES + CAT_FEATURES + PASSTHROUGH_FEATURES
    X = df[feature_cols]
    y = df["hubo_interaccion"]

    logger.info("Dataset: %s filas, %s columnas de entrada", X.shape[0], X.shape[1])
    logger.info("Distribución de clases: %s positivos (%.2f%%)", y.sum(), (y.mean() * 100))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    candidatos = {
        "Regresión Logística": LogisticRegression(class_weight="balanced", random_state=RANDOM_STATE, max_iter=1000),
        "Random Forest": RandomForestClassifier(
            n_estimators=180, max_depth=7, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "Hist Gradient Boosting": HistGradientBoostingClassifier(
            class_weight="balanced", max_iter=120, random_state=RANDOM_STATE
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    scoring = ["accuracy", "precision", "recall", "f1", "roc_auc"]

    logger.info("--- Validación Cruzada (5-Fold Stratified, datos sintéticos) ---")
    for nombre, mod in candidatos.items():
        pipe_cv = Pipeline([("prep", construir_preprocesador()), ("clf", mod)])
        scores = cross_validate(pipe_cv, X_train, y_train, cv=cv, scoring=scoring)
        logger.info(
            "%-24s | Recall: %.4f | ROC-AUC: %.4f | F1: %.4f",
            nombre,
            scores["test_recall"].mean(),
            scores["test_roc_auc"].mean(),
            scores["test_f1"].mean(),
        )

    # Entrenar pipeline final unificado con Random Forest
    mejor_clasificador = RandomForestClassifier(
        n_estimators=180, max_depth=7, class_weight="balanced", random_state=RANDOM_STATE
    )
    pipeline_final = Pipeline([
        ("prep", construir_preprocesador()),
        ("clf", mejor_clasificador),
    ])
    pipeline_final.fit(X_train, y_train)

    y_pred = pipeline_final.predict(X_test)
    y_prob = pipeline_final.predict_proba(X_test)[:, 1]

    auc_test = roc_auc_score(y_test, y_prob)
    rec_test = recall_score(y_test, y_pred)
    prec_test = precision_score(y_test, y_pred)
    f1_test = f1_score(y_test, y_pred)

    logger.info("--- Evaluación Final en Test Set (20%% no visto, datos sintéticos) ---")
    logger.info("Modelo seleccionado: RandomForestClassifier (n_estimators=180, max_depth=7)")
    logger.info("ROC-AUC:   %.4f", auc_test)
    logger.info("Recall:    %.4f", rec_test)
    logger.info("Precision: %.4f", prec_test)
    logger.info("F1-Score:  %.4f", f1_test)
    logger.info("\nReporte de Clasificación:\n%s", classification_report(y_test, y_pred))

    # Obtener importancia de características del Random Forest
    transformer = pipeline_final.named_steps["prep"]
    num_cols = transformer.named_transformers_["num"].get_feature_names_out(NUM_FEATURES)
    cat_cols = transformer.named_transformers_["cat"].get_feature_names_out(CAT_FEATURES)
    feature_names = list(num_cols) + list(cat_cols) + PASSTHROUGH_FEATURES

    importancias = mejor_clasificador.feature_importances_
    ranking_importancias = sorted(
        [{"feature": f, "importance": round(float(imp), 4)} for f, imp in zip(feature_names, importancias)],
        key=lambda x: x["importance"],
        reverse=True,
    )

    # Guardar únicamente el pipeline unificado (sin .pkl duplicados) y la explicabilidad
    PIPELINE_OUTPUT_PKL.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline_final, PIPELINE_OUTPUT_PKL)

    with open(EXPLAIN_OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(ranking_importancias, f, indent=2, ensure_ascii=False)

    logger.info("✓ Pipeline unificado guardado en: %s", PIPELINE_OUTPUT_PKL)
    logger.info("✓ Factores de explicabilidad guardados en: %s", EXPLAIN_OUTPUT_JSON)


if __name__ == "__main__":
    main()
