"""
Pruebas del Pipeline Auxiliar (Random Forest) y Manejo de Errores — Safe-AI
===========================================================================
Verifica la estabilidad del pipeline unificado, los factores de perfil y que
un fallo o ausencia del modelo lance ModelInferenceError en lugar de devolver 0.
"""

from pathlib import Path

import pytest

from src.services.clinical_engine import ClinicalEngine, ModelInferenceError, clinical_engine


def test_pipeline_loads_properly():
    """El pipeline entrenado (único artefacto pipeline_riesgo.pkl) debe cargar correctamente."""
    assert clinical_engine.pipeline is not None


def test_vulnerability_score_range():
    """El score predicho debe ser estrictamente una probabilidad [0.0, 1.0]."""
    res = clinical_engine.evaluar_vulnerabilidad_paciente(
        edad=78,
        genero="M",
        condiciones_previas="Insuficiencia Cardíaca Congestiva (NYHA III)",
        especialidad="Cardiología",
        nombres_medicamentos=["Acenocumarol", "Furosemida", "Digoxina", "Ibuprofeno"],
    )
    assert 0.0 <= res["score_probabilidad"] <= 1.0
    assert 0.0 <= res["porcentaje_riesgo"] <= 100.0
    assert res["nivel"] in ["Bajo", "Moderado", "Alto"]
    assert "RandomForestClassifier" in res["modelo"]
    assert len(res["factores_relevantes"]) > 0


def test_polypharmacy_elderly_higher_risk_than_young_single():
    """Un perfil mayor con polifarmacia debe presentar mayor score que un perfil joven con un fármaco."""
    res_geriatrico = clinical_engine.evaluar_vulnerabilidad_paciente(
        edad=82,
        genero="F",
        condiciones_previas="Fibrilación Auricular y Fallo Cardíaco Leve",
        especialidad="Geriatría",
        nombres_medicamentos=["Acenocumarol", "Furosemida", "Digoxina", "Ibuprofeno", "Enalapril"],
    )

    res_joven = clinical_engine.evaluar_vulnerabilidad_paciente(
        edad=24,
        genero="M",
        condiciones_previas="Ninguna",
        especialidad="Medicina General",
        nombres_medicamentos=["Paracetamol"],
    )

    assert res_geriatrico["score_probabilidad"] > res_joven["score_probabilidad"]


def test_missing_pipeline_raises_error_instead_of_zero():
    """Si el archivo del pipeline no existe, debe lanzar ModelInferenceError (nunca devolver riesgo 0)."""
    engine_sin_modelo = ClinicalEngine(pipeline_path=Path("prototype/models/no_existe.pkl"))
    with pytest.raises(ModelInferenceError):
        engine_sin_modelo.evaluar_vulnerabilidad_paciente(
            edad=70,
            genero="M",
            condiciones_previas="Hipertensión",
            especialidad="Cardiología",
            nombres_medicamentos=["Acenocumarol", "Ibuprofeno"],
        )


def test_broken_pipeline_raises_error_instead_of_zero():
    """Si predict_proba lanza una excepción, debe propagarse como ModelInferenceError."""
    class BrokenPipeline:
        def predict_proba(self, _df):
            raise ValueError("Error simulado de inferencia")

    engine_roto = ClinicalEngine()
    engine_roto._pipeline = BrokenPipeline()
    with pytest.raises(ModelInferenceError, match="Error simulado de inferencia"):
        engine_roto.evaluar_vulnerabilidad_paciente(
            edad=70,
            genero="M",
            condiciones_previas="Hipertensión",
            especialidad="Cardiología",
            nombres_medicamentos=["Acenocumarol", "Ibuprofeno"],
        )


def test_corrupted_pipeline_raises_error_instead_of_zero(tmp_path):
    """Si el archivo del pipeline está corrupto o es incompatible, debe lanzar ModelInferenceError."""
    bad_pkl = tmp_path / "corrupto.pkl"
    bad_pkl.write_bytes(b"not a valid joblib pickle")

    engine_corrupto = ClinicalEngine(pipeline_path=bad_pkl)
    with pytest.raises(ModelInferenceError, match="Error al cargar el pipeline"):
        engine_corrupto.evaluar_vulnerabilidad_paciente(
            edad=70,
            genero="M",
            condiciones_previas="Hipertensión",
            especialidad="Cardiología",
            nombres_medicamentos=["Acenocumarol", "Ibuprofeno"],
        )
