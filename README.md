> **Prototipo con datos sintéticos:** **Safe-AI** es un prototipo técnico y educativo construido con **datos sintéticos**. No es un producto clínico real, no cuenta con certificación sanitaria y no debe utilizarse para tomar decisiones médicas.

# 🛡️ Safe-AI — Prototipo de Motor de Reglas Farmacológicas y API CDS Hooks

<div align="center">

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![HL7 FHIR CDS Hooks](https://img.shields.io/badge/HL7_FHIR-CDS_Hooks-E65100?logo=hl7&logoColor=white)](https://cds-hooks.hl7.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.5+-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-000000?logo=next.js&logoColor=white)](https://nextjs.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-38B2AC?logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Docker Ready](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## 📖 Descripción General

**Safe-AI** es un prototipo de arquitectura de software orientado a la verificación de prescripciones sobre una **cohorte sintética** (escenario simulado *FritzeFriends*). Su núcleo es un **sistema determinista de reglas** respaldado por SQLite, acompañado de una API FastAPI compatible con el formato **HL7 FHIR CDS Hooks**, una interfaz interactiva en **Streamlit**, una demo web en **Next.js**, pruebas automatizadas, Docker y CI.

### Componentes principales
1. **Motor Determinista de Reglas Fármaco-Fármaco (DDI):** Consulta conmutativa en SQLite (`Interacciones`) que identifica pares de principios activos registrados en el catálogo local, distingue conflictos con medicación crónica previa frente a nuevas recetas y muestra alternativas configuradas en la tabla.
2. **Motor Determinista de Contraindicaciones Fármaco-Enfermedad:** Cruce de principios activos contra las comorbilidades del perfil sintético del paciente (`Contraindicaciones`).
3. **API REST y HL7 FHIR CDS Hooks:** Endpoints `/api/v1/audit-prescription`, `/cds-services` y `/cds-services/medication-prescribe` construidos con FastAPI y Pydantic.
4. **Estimador Auxiliar con Random Forest (Datos Sintéticos):** Pipeline único de `scikit-learn` (`RandomForestClassifier` + preprocesador en `prototype/models/pipeline_riesgo.pkl`).
   - **Limitación explícita:** en la cohorte sintética no existen desenlaces clínicos reales, por lo que la variable objetivo `hubo_interaccion` replica exactamente lo que ya calcula el motor determinista de reglas. Por tanto, **Safe-AI debe entenderse como un sistema basado en reglas** y el Random Forest actúa únicamente como módulo exploratorio auxiliar.
   - **Manejo explícito de fallos:** si `pipeline_riesgo.pkl` no existe o falla durante la inferencia, `ClinicalEngine.evaluar_vulnerabilidad_paciente()` lanza `ModelInferenceError` (la API responde `HTTP 503` y Streamlit muestra un error explícito en pantalla; nunca devuelve riesgo `0%` silenciosamente).
5. **Ingesta Exploratoria OpenFDA (FAERS) y Utilidad PRR/ROR:** Script de descarga de muestra real desde la API pública de OpenFDA (`src/fetch_openfda_data.py`) y módulo de cálculo de desproporcionalidad (`src/services/signal_detection.py`) como base para el siguiente paso con datos reales.

---

## 🧪 Escenario Simulado (Datos Sintéticos)

El repositorio incluye el generador `database/seed.py`, que construye una base SQLite local (`database/hospital.db`) sobre un escenario ficticio (*FritzeFriends*):
- **300 pacientes sintéticos** con perfiles de edad y comorbilidades simuladas.
- **12 médicos simulados** y **903 consultas sintéticas** con prescripciones generadas aleatoriamente (semilla fija `42`).
- **Catálogo de referencia del prototipo** con principios activos, tabla de interacciones y tabla de contraindicaciones.

Todos los historiales de pacientes, médicos y consultas son **inventados para pruebas técnicas**.

---

## 📂 Arquitectura del Repositorio

```text
Safe-AI/
├── .github/
│   └── workflows/ci.yml               # Integración Continua (Ruff, Pytest y build Next.js)
├── .gitattributes                     # Configuración de GitHub Linguist
├── data/
│   ├── processed/
│   │   └── datos_limpios.csv          # Dataset sintético procesado (903 consultas)
│   └── raw/                           # CSV exportados de SQLite + muestra openfda_adverse_events.csv
├── database/
│   ├── diagrama_ER.png                # Diagrama Entidad-Relación
│   ├── hospital.db                    # Base SQLite sintética del prototipo
│   ├── schema.sql                     # Esquema relacional DDL
│   └── seed.py                        # Generador reproducible de cohorte sintética y reglas
├── docs/
│   ├── 01_definicion_startup.md       # Definición conceptual del prototipo y arquitectura
│   ├── 02_ficha_cliente.md            # Escenario ficticio FritzeFriends y modelo de datos
│   └── 03_cumplimiento_regulatorio_samd.md # Notas conceptuales de riesgos técnicos y alcance
├── frontend/                          # Landing de demostración (Next.js 14, Tailwind CSS)
│   ├── app/
│   ├── components/
│   ├── context/
│   ├── data/
│   └── package.json
├── notebooks/                         # Notebooks ejecutados con salidas reales
│   ├── 01_data_generation.ipynb       # Inspección del esquema SQLite e integridad referencial
│   ├── 02_exploratory_analysis.ipynb  # EDA de la cohorte sintética
│   └── 03_model_training.ipynb        # Comparativa ML, Random Forest y ejemplo PRR/ROR
├── prototype/                         # Interfaz interactiva Streamlit
│   ├── app.py                         # App Streamlit multilingüe (ES / EN / DE)
│   ├── translations.py                # Diccionario de traducciones
│   └── models/
│       ├── pipeline_riesgo.pkl        # Único artefacto ML serializado (Pipeline + RandomForest)
│       └── explicabilidad.json        # Importancias de variables del Random Forest
├── src/
│   ├── api/
│   │   └── app.py                     # API FastAPI (REST + HL7 FHIR CDS Hooks)
│   ├── services/
│   │   ├── clinical_engine.py         # Motor de reglas + inferencia auxiliar con error explícito
│   │   └── signal_detection.py        # Cálculo de PRR, ROR, IC 95% y chi2 (FAERS)
│   ├── data_preprocessing.py          # ETL sobre SQLite -> data/processed/datos_limpios.csv
│   ├── train_model.py                 # Entrenamiento de RandomForest y exportación del pipeline
│   └── fetch_openfda_data.py          # Descarga de muestra desde OpenFDA FAERS
├── tests/                             # Suite Pytest (reglas, errores de modelo, API y PRR/ROR)
│   ├── test_interactions.py
│   ├── test_contraindications.py
│   ├── test_pipeline.py
│   ├── test_api.py
│   └── test_signal_detection.py
├── docker-compose.yml                 # Orquestación local (API, Streamlit y Next.js)
├── Dockerfile                         # Contenedor Python para Streamlit / FastAPI
├── pyproject.toml                     # Configuración de paquete, Ruff y Pytest
├── requirements.txt                   # Dependencias de ejecución
├── requirements-dev.txt               # Dependencias de desarrollo y pruebas
└── streamlit_app.py                   # Entrypoint raíz para Streamlit
```

---

## 🛠️ Instalación y Reproducción Local

### Prerrequisitos
* **Python 3.12+**
* **Node.js 20+** (opcional, solo para ejecutar `frontend/`)
* **Docker & Docker Compose** (opcional)

### 1. Clonar el repositorio e instalar dependencias

```bash
git clone https://github.com/anacolinaarismendi/Safe-AI.git
cd Safe-AI

python3 -m venv .venv
source .venv/bin/activate       # Linux / macOS
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 2. Reproducir la base sintética y el pipeline Random Forest

```bash
# 1. Generar la base SQLite sintética y CSVs en data/raw/
python database/seed.py

# 2. Procesar el dataset sintético -> data/processed/datos_limpios.csv
python src/data_preprocessing.py

# 3. Entrenar y serializar el pipeline único (Random Forest) -> prototype/models/pipeline_riesgo.pkl
python src/train_model.py
```

### 3. Ejecutar linter y tests

```bash
ruff check .
pytest tests/ -v
```

---

## 💻 Modos de Ejecución

### Opción A: Interfaz Interactiva (Streamlit)
```bash
streamlit run streamlit_app.py
```
Disponible en `http://localhost:8501`.

### Opción B: API REST y HL7 FHIR CDS Hooks (FastAPI)
```bash
uvicorn src.api.app:app --reload --port 8000
```
* **OpenAPI / Swagger:** `http://localhost:8000/docs`
* **Healthcheck:** `GET http://localhost:8000/health`
* **Auditoría REST:** `POST http://localhost:8000/api/v1/audit-prescription`
* **Discovery CDS Hooks:** `GET http://localhost:8000/cds-services`
* **Invocación CDS Hook:** `POST http://localhost:8000/cds-services/medication-prescribe`

Ejemplo de llamada al endpoint CDS Hooks:
```bash
curl -X POST "http://localhost:8000/cds-services/medication-prescribe" \
  -H "Content-Type: application/json" \
  -d '{
    "hook": "order-select",
    "hookInstance": "d1c2-3b4a",
    "context": {
      "patientId": "P-1001",
      "patientConditions": "Insuficiencia Cardíaca Congestiva (NYHA III)",
      "medications": ["Acenocumarol", "Ibuprofeno"]
    }
  }'
```

### Opción C: Frontend Demo (Next.js 14)
```bash
cd frontend
npm ci
npm run dev
```
Disponible en `http://localhost:3000`.

### Opción D: Docker Compose
```bash
docker compose up --build
```
* **Streamlit:** `http://localhost:8501`
* **FastAPI:** `http://localhost:8000`
* **Next.js:** `http://localhost:3000`

---

## 📊 Resultados del Modelo Auxiliar en los Notebooks (Datos Sintéticos)

Las siguientes métricas provienen directamente de la ejecución real de [notebooks/03_model_training.ipynb](notebooks/03_model_training.ipynb) sobre el dataset sintético (`N = 903` consultas; `722` entrenamiento, `181` prueba, `34.8%` clase positiva derivada de la tabla de reglas):

### Validación Cruzada (5-Fold Stratified CV — Train, `n = 722`)

| Modelo | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Regresión Logística (`class_weight="balanced"`) | 0.9169 | 0.9072 | 0.8485 | 0.8767 | 0.9643 |
| **Random Forest** (`n_estimators=180, max_depth=7`) *(usado en el prototipo)* | **0.9086** | **0.8868** | **0.8445** | **0.8650** | **0.9577** |
| Hist Gradient Boosting (`max_iter=120`) | 0.9016 | 0.8604 | 0.8565 | 0.8583 | 0.9613 |

### Evaluación en Test Set Independiente (20% no visto — `n = 181`)

| Modelo | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Regresión Logística (`class_weight="balanced"`) | 0.9171 | 0.8750 | 0.8889 | 0.8819 | 0.9696 |
| **Random Forest** (`n_estimators=180, max_depth=7`) *(usado en el prototipo)* | **0.8729** | **0.8571** | **0.7619** | **0.8067** | **0.9321** |
| Hist Gradient Boosting (`max_iter=120`) | 0.8564 | 0.8136 | 0.7619 | 0.7869 | 0.9404 |

> **Nota sobre interpretación:** Estas cifras **no** representan rendimiento clínico real. Son el resultado de entrenar clasificadores sobre una cohorte sintética donde la etiqueta `hubo_interaccion` se genera a partir de las mismas reglas que el motor determinista ya evalúa directamente.

---

## 🔬 Siguiente Paso con Datos Reales: OpenFDA FAERS y Detección de Señales (PRR / ROR)

Para evolucionar **Safe-AI** más allá de los datos sintéticos y abordar un objetivo independiente del motor de reglas, el siguiente paso técnico es trabajar sobre reportes reales de farmacovigilancia espontánea de **FAERS (OpenFDA)** utilizando métricas estándar de desproporcionalidad:

1. **Extracción desde OpenFDA (`api.fda.gov/drug/event.json`):** obtener conteos poblacionales completos de pares *(fármaco, reacción MedDRA PT)* y pares concomitantes *(fármaco A + fármaco B, reacción)* para construir la tabla de contingencia 2x2 `(a, b, c, d)`.
2. **Detección de señales con PRR y ROR** (implementada en [src/services/signal_detection.py](src/services/signal_detection.py)):
   - **PRR (*Proportional Reporting Ratio*):** `(a / (a + b)) / (c / (c + d))`
   - **ROR (*Reporting Odds Ratio*)** con intervalo de confianza al 95%: `(a * d) / (b * c)`
   - **Criterios de señal (Evans):** `a >= 3`, `PRR >= 2.0`, `chi² (Yates) >= 4.0` y límite inferior del IC 95% de ROR > `1.0`.
3. **Objetivo ML real (futuro):** predecir desenlaces graves reportados en FAERS (hospitalización o riesgo vital) o priorizar señales emergentes que no figuran todavía en las reglas deterministas.

---

## 📜 Licencia y Aviso

Distribuido bajo licencia **MIT** ([LICENSE](LICENSE)).  
Este software es únicamente un prototipo de ingeniería y ciencia de datos con datos sintéticos; no sustituye ningún criterio médico ni sistema sanitario certificado.

---

## 👩‍💻 Autora

Desarrollado por **[Ana Colina Arismendi](https://github.com/anacolinaarismendi)**.
