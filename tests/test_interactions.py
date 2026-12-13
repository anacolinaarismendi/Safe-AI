"""
Pruebas Unitarias del Motor de Interacciones — Safe-AI
=========================================================
Verifica la conmutatividad, detección precisa de gravedad y
sugerencias de alternativas terapéuticas.
"""

from src.services.clinical_engine import clinical_engine


def test_single_medication_no_interaction():
    """Un solo fármaco nunca debe generar interacción cruzada."""
    # Paracetamol (ID 15)
    conflictos = clinical_engine.verificar_interacciones([15])
    assert conflictos == []


def test_empty_medications_no_interaction():
    """Lista vacía devuelve sin errores."""
    conflictos = clinical_engine.verificar_interacciones([])
    assert conflictos == []


def test_known_severe_interaction_acenocumarol_ibuprofen():
    """Acenocumarol (2) + Ibuprofeno (9) debe activar alerta grave con alternativa."""
    conflictos = clinical_engine.verificar_interacciones([2, 9])
    assert len(conflictos) == 1
    c = conflictos[0]
    assert c["gravedad"] == "grave"
    assert "hemorr" in c["descripcion"].lower()
    assert c.get("alternativa_sugerida") is not None
    assert "paracetamol" in c["alternativa_sugerida"].lower()


def test_commutativity_of_interactions():
    """El orden de los IDs en la lista no altera la detección."""
    res_direct = clinical_engine.verificar_interacciones([19, 33])  # Lisinopril (19) + Espironolactona (33)
    res_inverse = clinical_engine.verificar_interacciones([33, 19])

    assert len(res_direct) == 1
    assert len(res_inverse) == 1
    assert res_direct[0]["id_interaccion"] == res_inverse[0]["id_interaccion"]


def test_statin_macrolide_interaction():
    """Simvastatina (42) + Claritromicina (60) debe alertar sobre rabdomiólisis."""
    conflictos = clinical_engine.verificar_interacciones([42, 60])
    assert len(conflictos) >= 1
    assert any("rabdomiólisis" in c["descripcion"].lower() for c in conflictos)


def test_classify_origin_of_risk():
    """Verifica que se distinga entre conflicto con medicación previa vs nuevos fármacos."""
    conflictos = clinical_engine.verificar_interacciones([2, 9])
    inter = conflictos[0]

    # Escenario 1: Acenocumarol es crónico (activo) e Ibuprofeno es nuevo
    origen_cronico = clinical_engine.clasificar_origen_interaccion(
        inter, ids_activos=[2], ids_nuevos=[9]
    )
    assert origen_cronico == "conflicto_con_cronico"

    # Escenario 2: Ambos son nuevos en la misma consulta
    origen_nuevo = clinical_engine.clasificar_origen_interaccion(
        inter, ids_activos=[], ids_nuevos=[2, 9]
    )
    assert origen_nuevo == "conflicto_entre_nuevos"
