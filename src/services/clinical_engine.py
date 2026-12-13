"""
Motor de Reglas Farmacológicas y Estimador Auxiliar — Safe-AI
=============================================================
Prototipo educativo y técnico con datos sintéticos (no es un producto clínico).

Centraliza la lógica de auditoría de prescripciones:
1. Reglas deterministas de interacciones Fármaco-Fármaco (DDI) con alternativas.
2. Reglas deterministas de contraindicaciones Fármaco-Enfermedad (Drug-Disease).
3. Clasificación del origen del conflicto (medicación crónica vs. nueva prescripción).
4. Estimador auxiliar de perfil de vulnerabilidad mediante Random Forest entrenado
   sobre la cohorte sintética (donde el target replica el motor de reglas).

Autor: Safe-AI
"""

import sqlite3
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = BASE_DIR / "database" / "hospital.db"
PIPELINE_PATH = BASE_DIR / "prototype" / "models" / "pipeline_riesgo.pkl"
EXPLAIN_PATH = BASE_DIR / "prototype" / "models" / "explicabilidad.json"


class ModelInferenceError(RuntimeError):
    """Error explícito cuando el modelo predictivo no está disponible o falla en inferencia."""


class ClinicalEngine:
    def __init__(self, db_path: Path | None = None, pipeline_path: Path | None = None):
        self.db_path = db_path or DB_PATH
        self.pipeline_path = pipeline_path or PIPELINE_PATH
        self._pipeline = None
        self._explain_factors = None

    @property
    def pipeline(self):
        if self._pipeline is None and self.pipeline_path.exists():
            try:
                self._pipeline = joblib.load(self.pipeline_path)
            except Exception as exc:
                raise ModelInferenceError(
                    f"Error al cargar el pipeline del modelo desde '{self.pipeline_path}': {exc}. "
                    "Ejecute `python src/train_model.py` para regenerarlo con la versión actual de scikit-learn."
                ) from exc
        return self._pipeline

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def verificar_interacciones(self, ids_medicamentos: list[int]) -> list[dict[str, Any]]:
        """Busca interacciones farmacológicas registradas en el catálogo entre los fármacos dados."""
        ids_unicos = list(set(ids_medicamentos))
        if len(ids_unicos) < 2:
            return []

        placeholders = ",".join(["?"] * len(ids_unicos))
        query = f"""
            SELECT
                i.id_interaccion, i.gravedad, i.descripcion, i.alternativa_sugerida,
                i.id_medicamento_1, i.id_medicamento_2,
                m1.principio_activo AS med1, m1.nombre_comercial AS com1,
                m2.principio_activo AS med2, m2.nombre_comercial AS com2
            FROM Interacciones i
            JOIN Medicamentos m1 ON i.id_medicamento_1 = m1.id_medicamento
            JOIN Medicamentos m2 ON i.id_medicamento_2 = m2.id_medicamento
            WHERE i.id_medicamento_1 IN ({placeholders}) AND i.id_medicamento_2 IN ({placeholders})
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, ids_unicos + ids_unicos)
            rows = cursor.fetchall()

        return [dict(r) for r in rows]

    def verificar_contraindicaciones(self, ids_medicamentos: list[int], condicion_paciente: str) -> list[dict[str, Any]]:
        """Evalúa si algún fármaco prescrito figura como contraindicado para la patología indicada."""
        if not ids_medicamentos or not condicion_paciente:
            return []

        cond_norm = condicion_paciente.lower().strip()
        if "ninguna" in cond_norm or not cond_norm:
            return []

        ids_unicos = list(set(ids_medicamentos))
        placeholders = ",".join(["?"] * len(ids_unicos))
        query = f"""
            SELECT
                c.id_contraindicacion, c.condicion, c.gravedad, c.advertencia, c.alternativa_sugerida,
                m.id_medicamento, m.principio_activo, m.nombre_comercial
            FROM Contraindicaciones c
            JOIN Medicamentos m ON c.id_medicamento = m.id_medicamento
            WHERE c.id_medicamento IN ({placeholders})
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, ids_unicos)
            rows = cursor.fetchall()

        contraindicaciones_activas = []
        for r in rows:
            cond_reg = r["condicion"].lower()
            # Cruce semántico simple de la condición por coincidencia de palabras clave
            keywords = [w for w in cond_reg.split() if len(w) > 3]
            if any(kw in cond_norm for kw in keywords) or cond_reg in cond_norm or cond_norm in cond_reg:
                contraindicaciones_activas.append(dict(r))

        return contraindicaciones_activas

    def clasificar_origen_interaccion(
        self, interaccion: dict[str, Any], ids_activos: list[int], ids_nuevos: list[int]
    ) -> str:
        """Determina si el conflicto involucra medicación crónica activa previa o solo nuevas recetas."""
        id1 = interaccion["id_medicamento_1"]
        id2 = interaccion["id_medicamento_2"]

        involucra_activo = (id1 in ids_activos) or (id2 in ids_activos)
        involucra_nuevo = (id1 in ids_nuevos) or (id2 in ids_nuevos)

        if involucra_activo and involucra_nuevo:
            return "conflicto_con_cronico"
        elif not involucra_activo:
            return "conflicto_entre_nuevos"
        return "conflicto_previo_persistente"

    def evaluar_vulnerabilidad_paciente(
        self,
        edad: int,
        genero: str,
        condiciones_previas: str,
        especialidad: str,
        nombres_medicamentos: list[str]
    ) -> dict[str, Any]:
        """Calcula el score auxiliar de riesgo con Random Forest entrenado sobre datos sintéticos.

        Lanza ModelInferenceError si el pipeline no está disponible o falla durante la inferencia,
        evitando devolver silenciosamente un riesgo de 0%.
        """
        num_meds = len(nombres_medicamentos)
        meds_text = " ".join([m.lower() for m in nombres_medicamentos])

        tiene_anticoagulante = int(any(k in meds_text for k in ['warfarina', 'sintrom', 'acenocumarol', 'aspirina', 'clopidogrel', 'apixabán', 'rivaroxabán']))
        tiene_aine = int(any(k in meds_text for k in ['ibuprofeno', 'naproxeno', 'diclofenaco', 'ketorolaco', 'celecoxib']))
        tiene_cardiovascular = int(any(k in meds_text for k in ['lisinopril', 'enalapril', 'ramipril', 'espironolactona', 'furosemida', 'amiodarona', 'digoxina']))
        tiene_psicofarmaco = int(any(k in meds_text for k in ['sertralina', 'fluoxetina', 'escitalopram', 'tramadol', 'lorazepam', 'diazepam']))

        input_df = pd.DataFrame([{
            "edad": int(edad),
            "num_medicamentos": num_meds,
            "genero": genero.lower().strip(),
            "condiciones_previas": condiciones_previas.lower().strip(),
            "especialidad": especialidad.lower().strip(),
            "tiene_anticoagulante": tiene_anticoagulante,
            "tiene_aine": tiene_aine,
            "tiene_cardiovascular": tiene_cardiovascular,
            "tiene_psicofarmaco": tiene_psicofarmaco,
            "es_polifarmacia": int(num_meds >= 3),
            "hiper_polifarmacia": int(num_meds >= 5),
            "es_mayor_65": int(edad >= 65)
        }])

        pipeline = self.pipeline
        if pipeline is None:
            raise ModelInferenceError(
                f"El pipeline del modelo no está disponible en '{self.pipeline_path}'. "
                "Ejecute `python src/train_model.py` antes de evaluar el riesgo."
            )

        try:
            prob_riesgo = float(pipeline.predict_proba(input_df)[0, 1])
        except Exception as exc:
            raise ModelInferenceError(
                f"Error en la inferencia del modelo de riesgo: {exc}"
            ) from exc

        # Factores de perfil relevantes
        factores_riesgo = []
        if edad >= 65:
            factores_riesgo.append(f"Paciente geriátrico ({edad} años)")
        if num_meds >= 5:
            factores_riesgo.append(f"Hiperpolifarmacia ({num_meds} fármacos)")
        elif num_meds >= 3:
            factores_riesgo.append(f"Polifarmacia activa ({num_meds} fármacos)")
        if tiene_anticoagulante:
            factores_riesgo.append("Terapia antitrombótica/anticoagulante")
        if tiene_aine:
            factores_riesgo.append("Antiinflamatorios no esteroideos (AINEs)")
        if tiene_cardiovascular:
            factores_riesgo.append("Fármacos cardiovasculares")
        if tiene_psicofarmaco:
            factores_riesgo.append("Psicofármacos con acción sobre SNC")

        return {
            "score_probabilidad": round(prob_riesgo, 4),
            "porcentaje_riesgo": round(prob_riesgo * 100, 1),
            "nivel": "Alto" if prob_riesgo >= 0.60 else ("Moderado" if prob_riesgo >= 0.35 else "Bajo"),
            "modelo": "RandomForestClassifier (auxiliar sobre datos sintéticos)",
            "factores_relevantes": factores_riesgo
        }


# Instancia singleton para uso rápido
clinical_engine = ClinicalEngine()
