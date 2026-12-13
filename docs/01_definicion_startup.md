# Safe-AI — Definición Conceptual del Prototipo

> **Aviso importante:** **Safe-AI** es un prototipo educativo y técnico construido con **datos sintéticos**. El caso de negocio y el cliente descrito (*FritzeFriends*) son un **escenario ficticio** creado como ejercicio de arquitectura e ingeniería de datos. Este software no es un producto clínico real ni cuenta con certificación sanitaria.

**Proyecto:** Safe-AI  
**Tipo:** Prototipo técnico de sistema basado en reglas farmacológicas + estimador ML auxiliar  
**Versión:** 1.2.0  

---

## 1. Resumen del Prototipo

**Safe-AI** es un prototipo de software que demuestra cómo estructurar un motor determinista de verificación de interacciones fármaco-fármaco y contraindicaciones fármaco-enfermedad junto con:
- Una base de datos relacional SQLite poblada con una **cohorte sintética** (`database/seed.py`).
- Una API REST con **FastAPI** y endpoints compatibles con el formato **HL7 FHIR CDS Hooks** (`src/api/app.py`).
- Una interfaz interactiva de demostración en **Streamlit** (`prototype/app.py`) y una landing de prueba en **Next.js 14** (`frontend/`).
- Un clasificador **Random Forest** auxiliar entrenado sobre la cohorte sintética (`src/train_model.py`), documentando de forma transparente que el target sintético replica el motor de reglas.

---

## 2. Principios Técnicos del Diseño

1. **Reglas deterministas como fuente principal:** Las incompatibilidades conocidas entre principios activos se consultan de forma determinista sobre tablas relacionales conmutativas (`Interacciones` y `Contraindicaciones`), sin depender de modelos probabilísticos para reglas conocidas.
2. **Fallo explícito (Fail-Fast):** Si el pipeline del modelo auxiliar no existe o falla en inferencia, `ClinicalEngine` lanza `ModelInferenceError` y la API devuelve HTTP 503; nunca se oculta un fallo devolviendo riesgo `0%`.
3. **Transparencia metodológica:** Todos los pacientes, médicos, consultas y recetas locales son sintéticos. Las métricas del modelo solo se reportan tal como resultan de ejecutar los notebooks del repositorio.
4. **Enfoque Human-in-the-Loop:** En cualquier aplicación sanitaria futura, el software solo puede apoyar la revisión humana sin sustituir el criterio médico.

---

## 3. Problema Simulado (Escenario Ficticio FritzeFriends)

Para diseñar el esquema relacional y la arquitectura API se planteó un escenario ficticio (*FritzeFriends*) centrado en la polifarmacia:
- Cuando un paciente toma 5 medicamentos simultáneos existen 10 pares posibles que contrastar; con 7 medicamentos, 21 pares.
- Revisar combinaciones y contraindicaciones manualmente en consulta es propenso a omisiones, lo que motiva estudiar arquitecturas de reglas deterministas integrables vía **HL7 CDS Hooks**.

---

## 4. Arquitectura de Safe-AI

```mermaid
flowchart TD
    A[Solicitud de Auditoría: Streamlit o API REST / CDS Hooks] --> B[ClinicalEngine - Safe-AI]
    B --> C{Motor Determinista: SQLite}
    B --> D{Estimador Auxiliar: Random Forest}
    C -->|Reglas DDI y Contraindicaciones| E[Alertas + Alternativas del Catálogo]
    D -->|Perfil Sintético del Paciente| F[Score Auxiliar o ModelInferenceError]
    E --> G[Respuesta Estructurada JSON / Tarjetas CDS]
    F --> G
```

1. **Motor Determinista de Reglas:** Consulta directa de interacciones fármaco-fármaco y contraindicaciones fármaco-enfermedad en `database/hospital.db`.
2. **Estimador Auxiliar (Random Forest):** Pipeline único serializado en `prototype/models/pipeline_riesgo.pkl`. Como el target (`hubo_interaccion`) proviene de la misma tabla de reglas en la cohorte sintética, este componente tiene fines exploratorios/educativos y no aporta información adicional a las reglas sobre los mismos pares.

---

## 5. Siguiente Paso con Datos Reales: OpenFDA FAERS y PRR/ROR

Para evolucionar desde datos sintéticos hacia análisis reales de farmacovigilancia, el siguiente paso técnico es trabajar con reportes espontáneos reales de **OpenFDA FAERS** y algoritmos clásicos de detección de señales por desproporcionalidad:

- **PRR (*Proportional Reporting Ratio*):** compara la proporción de un evento adverso específico en reportes de un fármaco frente al resto de fármacos de FAERS.
- **ROR (*Reporting Odds Ratio*) e IC 95%:** mide la razón de momios de notificación en una tabla de contingencia 2x2.
- **Criterios de señal (Evans):** `n >= 3`, `PRR >= 2.0`, `chi2 >= 4.0` y límite inferior del IC 95% de ROR > 1.0.

El módulo `src/services/signal_detection.py` implementa la base matemática para estos cálculos y `src/fetch_openfda_data.py` muestra la ingesta inicial desde `api.fda.gov`.
