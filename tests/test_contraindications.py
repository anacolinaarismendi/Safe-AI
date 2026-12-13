"""
Pruebas Unitarias de Contraindicaciones Fármaco-Enfermedad — Safe-AI
======================================================================
Verifica que las patologías previas bloqueen fármacos incompatibles
y ofrezcan sugerencias clínicas.
"""

from src.services.clinical_engine import clinical_engine


def test_nsaid_contraindicated_in_heart_failure():
    """Ibuprofeno (9) en paciente con Insuficiencia Cardíaca Congestiva debe alertar."""
    contraind = clinical_engine.verificar_contraindicaciones(
        ids_medicamentos=[9],
        condicion_paciente="Insuficiencia Cardíaca Congestiva (NYHA III)"
    )
    assert len(contraind) >= 1
    c = contraind[0]
    assert c["gravedad"] in ["grave", "absoluta"]
    assert "paracetamol" in c["alternativa_sugerida"].lower()


def test_beta_blocker_contraindicated_in_asthma():
    """Carvedilol (32) en paciente con Asma / EPOC debe alertar broncoespasmo."""
    contraind = clinical_engine.verificar_contraindicaciones(
        ids_medicamentos=[32],
        condicion_paciente="EPOC y Asma Bronquial"
    )
    assert len(contraind) >= 1
    assert any("broncoespasmo" in c["advertencia"].lower() for c in contraind)


def test_healthy_patient_no_contraindications():
    """Paciente sin patologías no debe tener contraindicaciones."""
    contraind = clinical_engine.verificar_contraindicaciones(
        ids_medicamentos=[9, 15, 19],
        condicion_paciente="Ninguna (Control preventivo)"
    )
    assert contraind == []


def test_empty_condition_no_contraindications():
    """Condición vacía devuelve lista vacía sin excepción."""
    contraind = clinical_engine.verificar_contraindicaciones(
        ids_medicamentos=[9],
        condicion_paciente=""
    )
    assert contraind == []
