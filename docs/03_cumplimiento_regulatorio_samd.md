# Safe-AI — Notas Conceptuales de Diseño, Seguridad y Gobernanza

> **Aviso importante:** **Safe-AI** es un **prototipo educativo con datos sintéticos**. **NO es un producto sanitario**, **NO posee ninguna clasificación regulatoria ni certificación sanitaria** y **NO debe utilizarse en entornos asistenciales ni para decisiones médicas reales**.

---

## 1. Alcance Real del Prototipo

Este documento recoge únicamente consideraciones técnicas y conceptuales que deberían evaluarse si en el futuro se quisiera desarrollar un sistema real de apoyo a la prescripción, junto con las buenas prácticas de ingeniería ya aplicadas en el prototipo **Safe-AI**:

- **Datos sintéticos:** La base de datos local (`database/hospital.db`) contiene exclusivamente pacientes, médicos y consultas generados por código (`database/seed.py`). No procesa historias clínicas reales ni datos personales protegidos.
- **Motor determinista primero:** Las interacciones conocidas y las contraindicaciones registradas se verifican mediante consultas deterministas a SQLite.
- **Manejo explícito de errores:** Si el modelo Random Forest auxiliar falla o no se encuentra `pipeline_riesgo.pkl`, `ClinicalEngine` lanza `ModelInferenceError` (y la API responde `HTTP 503`), evitando devolver silenciosamente un riesgo `0%`.

---

## 2. Riesgos Técnicos Identificados en el Prototipo

| Riesgo Técnico | Descripción | Mitigación en el Prototipo Safe-AI |
| :--- | :--- | :--- |
| **Fallo silencioso del modelo ML** | Un error de carga o inferencia podría interpretarse erróneamente como «sin riesgo». | `evaluar_vulnerabilidad_paciente` lanza `ModelInferenceError`; la API devuelve `503` y Streamlit muestra `st.error`. |
| **Redundancia entre target ML y reglas** | El target `hubo_interaccion` en datos sintéticos replica la tabla de reglas. | Se documenta explícitamente que Safe-AI es un sistema de reglas con un modelo auxiliar exploratorio, y se propone migrar a datos reales (OpenFDA FAERS + PRR/ROR). |
| **Fatiga de alertas (*Alert Fatigue*)** | Exceso de alertas indiferenciadas reduce su utilidad. | Separación visual y en API entre niveles `grave` (`critical`) y `moderada`/`leve` (`warning`/`info`), distinguiendo conflicto con medicación crónica vs. nueva receta. |
| **Cobertura limitada del catálogo local** | Un catálogo demostrativo no cubre todos los fármacos ni dosificaciones reales. | Se indica expresamente en la UI, API y README que la ausencia de alertas solo significa «no registrado en el catálogo local del prototipo». |

---

## 3. Estándares Técnicos Explorados

- **Interoperabilidad:** El prototipo implementa endpoints de ejemplo siguiendo el formato de **HL7 CDS Hooks** (`/cds-services` y `/cds-services/medication-prescribe`) sobre FastAPI.
- **Privacidad por diseño (enfoque conceptual):** En un despliegue real con datos de pacientes sería obligatorio evaluar el cumplimiento legal aplicable (p. ej., RGPD en la UE), control de acceso, cifrado en tránsito/reposo, auditoría y validación clínica formal antes de cualquier uso asistencial.
- **Human-in-the-Loop:** Cualquier sistema de soporte a la prescripción debe funcionar estrictamente como ayuda informativa bajo supervisión profesional.
