"""
API REST y Servidor CDS Hooks (HL7 FHIR Interoperability) — Safe-AI
====================================================================
Prototipo educativo y técnico con datos sintéticos (no es un producto clínico).

Proporciona endpoints de demostración para auditoría de prescripciones:
1. Estándar HL7 CDS Hooks: /cds-services y /cds-services/medication-prescribe
2. Endpoint REST ligero: /api/v1/audit-prescription
3. Health check: /health

Autor: Safe-AI
"""

from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from src.services.clinical_engine import ModelInferenceError, clinical_engine

app = FastAPI(
    title="Safe-AI — Pharmacological Rules & Prototype CDS API",
    description=(
        "Prototipo educativo con datos sintéticos. Motor de reglas de interacciones "
        "fármaco-fármaco y contraindicaciones fármaco-enfermedad con interfaz compatible "
        "con HL7 FHIR CDS Hooks."
    ),
    version="1.2.0",
)


# ---------------------------------------------------------------------------
# Esquemas Pydantic para el Endpoint REST Directo
# ---------------------------------------------------------------------------
class PrescriptionAuditRequest(BaseModel):
    patient_id: int | None = Field(None, description="ID del paciente en la base de datos sintética")
    patient_age: int = Field(..., ge=0, le=120, description="Edad del paciente en años")
    patient_gender: str = Field(..., description="Género ('M', 'F' o 'Desconocido')")
    patient_conditions: str = Field(..., description="Patologías previas y comorbilidades")
    doctor_specialty: str = Field(..., description="Especialidad del médico prescriptor")
    active_medication_ids: list[int] = Field(default_factory=list, description="IDs de fármacos ya en toma crónica")
    new_medication_ids: list[int] = Field(..., min_length=1, description="IDs de los nuevos fármacos prescritos")


class PrescriptionAuditResponse(BaseModel):
    is_safe: bool
    summary: str
    total_medications: int
    interactions: list[dict[str, Any]]
    contraindications: list[dict[str, Any]]
    vulnerability_assessment: dict[str, Any]


# ---------------------------------------------------------------------------
# Esquemas CDS Hooks (HL7 FHIR)
# ---------------------------------------------------------------------------
class CDSSuggestion(BaseModel):
    label: str
    uuid: str = Field(default_factory=lambda: str(uuid4()))


class CDSSource(BaseModel):
    label: str = "Safe-AI Prototype Decision Support"
    url: str | None = "https://github.com/anacolinaarismendi/Safe-AI"


class CDSCard(BaseModel):
    summary: str
    indicator: str = Field(..., description="'info', 'warning', or 'critical'")
    detail: str
    source: CDSSource = Field(default_factory=CDSSource)
    suggestions: list[CDSSuggestion] | None = None


class CDSHooksResponse(BaseModel):
    cards: list[CDSCard]


class CDSHooksRequest(BaseModel):
    hook: str
    hookInstance: str
    context: dict[str, Any]
    prefetch: dict[str, Any] | None = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    return {
        "status": "healthy",
        "service": "Safe-AI Rules Engine (Synthetic Data Prototype)",
        "version": "1.2.0",
    }


@app.post("/api/v1/audit-prescription", response_model=PrescriptionAuditResponse)
def audit_prescription(request: PrescriptionAuditRequest):
    """Audita una prescripción mediante reglas deterministas y un estimador Random Forest auxiliar."""
    ids_totales = list(set(request.active_medication_ids + request.new_medication_ids))

    # 1. Interacciones Fármaco-Fármaco (motor de reglas)
    interacciones = clinical_engine.verificar_interacciones(ids_totales)

    # Añadir clasificación de origen del conflicto
    for inter in interacciones:
        inter["origen_riesgo"] = clinical_engine.clasificar_origen_interaccion(
            inter, request.active_medication_ids, request.new_medication_ids
        )

    # 2. Contraindicaciones Fármaco-Enfermedad (motor de reglas)
    contraindicaciones = clinical_engine.verificar_contraindicaciones(
        ids_totales, request.patient_conditions
    )

    # 3. Nombres de medicamentos para el estimador auxiliar
    nombres_meds = []
    with clinical_engine.get_connection() as conn:
        placeholders = ",".join(["?"] * len(ids_totales))
        cur = conn.cursor()
        cur.execute(f"SELECT principio_activo FROM Medicamentos WHERE id_medicamento IN ({placeholders})", ids_totales)
        nombres_meds = [r[0] for r in cur.fetchall()]

    # 4. Evaluación auxiliar de perfil de vulnerabilidad (Random Forest)
    try:
        vulnerabilidad = clinical_engine.evaluar_vulnerabilidad_paciente(
            edad=request.patient_age,
            genero=request.patient_gender,
            condiciones_previas=request.patient_conditions,
            especialidad=request.doctor_specialty,
            nombres_medicamentos=nombres_meds,
        )
    except ModelInferenceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Error al evaluar el modelo de riesgo auxiliar: {exc}",
        ) from exc

    tiene_graves = any(i.get("gravedad") == "grave" for i in interacciones)
    tiene_contraind_absolutas = any(c.get("gravedad") in ["grave", "absoluta"] for c in contraindicaciones)
    is_safe = not (tiene_graves or tiene_contraind_absolutas)

    if not is_safe:
        summary = "Alerta de prescripción: Se detectaron incompatibilidades graves en el catálogo de reglas."
    elif interacciones or contraindicaciones:
        summary = "Advertencia de prescripción: Se detectaron interacciones moderadas o precauciones registradas."
    else:
        summary = "Sin conflictos registrados en el catálogo de reglas del prototipo."

    return PrescriptionAuditResponse(
        is_safe=is_safe,
        summary=summary,
        total_medications=len(ids_totales),
        interactions=interacciones,
        contraindications=contraindicaciones,
        vulnerability_assessment=vulnerabilidad,
    )


# ---------------------------------------------------------------------------
# CDS Hooks Discovery & Invocation
# ---------------------------------------------------------------------------
@app.get("/cds-services")
def cds_services_discovery():
    """Descubrimiento de servicios estándar de HL7 CDS Hooks."""
    return {
        "services": [
            {
                "hook": "order-select",
                "title": "Safe-AI Pharmacological Rules Audit (Prototype)",
                "description": "Verifica interacciones fármaco-fármaco y contraindicaciones registradas en el catálogo del prototipo.",
                "id": "medication-prescribe",
                "prefetch": {
                    "patient": "Patient/{{context.patientId}}"
                },
            }
        ]
    }


@app.post("/cds-services/medication-prescribe", response_model=CDSHooksResponse)
def cds_medication_prescribe(hook_request: CDSHooksRequest):
    """Ejecución del gancho CDS Hook 'order-select' / 'order-sign' de HL7 FHIR."""
    context = hook_request.context
    medications = context.get("medications", [])
    patient_condition = context.get("patientConditions", "Ninguna")
    cards: list[CDSCard] = []

    # Obtener IDs de medicamentos desde el catálogo SQLite
    med_ids = []
    with clinical_engine.get_connection() as conn:
        for med_name in medications:
            row = conn.execute(
                "SELECT id_medicamento FROM Medicamentos WHERE LOWER(principio_activo) = LOWER(?) LIMIT 1",
                (med_name.strip(),),
            ).fetchone()
            if row:
                med_ids.append(row[0])

    if len(med_ids) >= 2:
        interacciones = clinical_engine.verificar_interacciones(med_ids)
        for i in interacciones:
            indicator = "critical" if i["gravedad"] == "grave" else "warning"
            suggs = None
            if i.get("alternativa_sugerida"):
                suggs = [CDSSuggestion(label=i["alternativa_sugerida"])]

            cards.append(
                CDSCard(
                    summary=f"Incompatibilidad Farmacológica ({i['gravedad'].upper()}): {i['med1']} + {i['med2']}",
                    indicator=indicator,
                    detail=f"{i['descripcion']} Alternativa: {i.get('alternativa_sugerida', 'Consultar protocolo')}",
                    suggestions=suggs,
                )
            )

    if med_ids and patient_condition:
        contraindicaciones = clinical_engine.verificar_contraindicaciones(med_ids, patient_condition)
        for c in contraindicaciones:
            indicator = "critical" if c["gravedad"] in ["grave", "absoluta"] else "warning"
            suggs = None
            if c.get("alternativa_sugerida"):
                suggs = [CDSSuggestion(label=c["alternativa_sugerida"])]

            cards.append(
                CDSCard(
                    summary=f"Contraindicación Registrada: {c['principio_activo']} ante {c['condicion']}",
                    indicator=indicator,
                    detail=f"{c['advertencia']} Alternativa: {c.get('alternativa_sugerida', 'Revisar alternativa')}",
                    suggestions=suggs,
                )
            )

    if not cards:
        cards.append(
            CDSCard(
                summary="Prescripción revisada sin conflictos en el catálogo",
                indicator="info",
                detail="Safe-AI ha verificado la lista de fármacos y comorbilidades en la base de reglas sintética sin hallar interacciones registradas.",
            )
        )

    return CDSHooksResponse(cards=cards)
