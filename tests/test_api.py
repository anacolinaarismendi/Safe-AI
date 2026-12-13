"""
Pruebas de la API REST y Estándar HL7 CDS Hooks — Safe-AI
=========================================================
Verifica los endpoints de auditoría, el manejo explícito de errores del modelo
y la compatibilidad con HL7 FHIR CDS Hooks.
"""

from fastapi.testclient import TestClient

from src.api.app import app
from src.services.clinical_engine import ModelInferenceError, clinical_engine

client = TestClient(app)


def test_health_endpoint():
    """El endpoint de salud debe responder 200 OK con el nombre Safe-AI."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "Safe-AI" in data["service"]


def test_cds_services_discovery():
    """El catálogo de ganchos CDS Hooks debe exponer el servicio 'medication-prescribe'."""
    response = client.get("/cds-services")
    assert response.status_code == 200
    data = response.json()
    assert "services" in data
    assert any(s["id"] == "medication-prescribe" for s in data["services"])


def test_audit_prescription_endpoint_unsafe():
    """Prescripción de Acenocumarol + Ibuprofeno debe resultar en is_safe=False."""
    payload = {
        "patient_id": 101,
        "patient_age": 74,
        "patient_gender": "M",
        "patient_conditions": "Fibrilación Auricular",
        "doctor_specialty": "Cardiología",
        "active_medication_ids": [2],   # Acenocumarol
        "new_medication_ids": [9],      # Ibuprofeno
    }
    response = client.post("/api/v1/audit-prescription", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["is_safe"] is False
    assert len(data["interactions"]) >= 1
    assert data["total_medications"] == 2


def test_audit_prescription_endpoint_safe():
    """Prescripción de Paracetamol solo debe resultar en is_safe=True."""
    payload = {
        "patient_id": 102,
        "patient_age": 35,
        "patient_gender": "F",
        "patient_conditions": "Ninguna",
        "doctor_specialty": "Medicina General",
        "active_medication_ids": [],
        "new_medication_ids": [15],     # Paracetamol
    }
    response = client.post("/api/v1/audit-prescription", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["is_safe"] is True
    assert len(data["interactions"]) == 0


def test_audit_prescription_returns_503_when_model_fails(monkeypatch):
    """Si el modelo auxiliar falla, la API debe responder HTTP 503 y nunca devolver riesgo 0."""
    def _fail(*args, **kwargs):
        raise ModelInferenceError("Modelo no disponible")

    monkeypatch.setattr(clinical_engine, "evaluar_vulnerabilidad_paciente", _fail)

    payload = {
        "patient_id": 103,
        "patient_age": 65,
        "patient_gender": "M",
        "patient_conditions": "Hipertensión",
        "doctor_specialty": "Cardiología",
        "active_medication_ids": [2],
        "new_medication_ids": [9],
    }
    response = client.post("/api/v1/audit-prescription", json=payload)
    assert response.status_code == 503
    assert "Modelo no disponible" in response.json()["detail"]


def test_cds_hooks_medication_prescribe_critical_card():
    """Invocación de CDS Hooks con fármacos incompatibles debe devolver tarjeta 'critical'."""
    payload = {
        "hook": "order-select",
        "hookInstance": "d4d2b957-4a93-476d-870b-5d47074f2ddc",
        "context": {
            "patientId": "123",
            "patientConditions": "Insuficiencia Cardíaca Congestiva (NYHA III)",
            "medications": ["Acenocumarol", "Ibuprofeno"],
        },
    }
    response = client.post("/cds-services/medication-prescribe", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "cards" in data
    assert len(data["cards"]) >= 1
    assert any(card["indicator"] == "critical" for card in data["cards"])
