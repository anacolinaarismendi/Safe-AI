# Safe-AI — Escenario Simulado de Caso de Estudio (FritzeFriends)

> **Aviso importante:** Este documento describe un **escenario ficticio** utilizado exclusivamente para diseñar el esquema de base de datos, la API y la cohorte sintética del prototipo **Safe-AI**. *FritzeFriends* no es un cliente real ni los volúmenes indicados corresponden a un hospital real.

## 1. Descripción del Escenario Ficticio
* **Organización simulada:** FritzeFriends (red ficticia de atención primaria y urgencias).
* **Propósito en el prototipo:** Definir entidades realistas (`Pacientes`, `Medicos`, `Medicamentos`, `Consultas`, `Recetas`, `Interacciones`, `Contraindicaciones`) que permitan ejercitar un motor de reglas determinista y endpoints HL7 FHIR CDS Hooks en un entorno controlado.
* **Perfil de pruebas:** Consultas simuladas de Medicina General, Urgencias, Geriatría, Cardiología y otras especialidades con pacientes sintéticos bajo polifarmacia.

## 2. Flujo Simulado
* **Proceso modelado:** Verificación de nuevas recetas frente a la medicación activa previa del paciente y sus comorbilidades registradas.
* **Necesidad técnica modelada:** Automatizar el cruce conmutativo de pares de fármacos y contraindicaciones fármaco-enfermedad mediante una consulta rápida a una base de reglas estructurada y exponerlo tanto en UI como en API REST / CDS Hooks.

## 3. Modelo de Datos Relacional (`database/schema.sql`)

```mermaid
erDiagram
  PACIENTES ||--o{ CONSULTAS : "tiene"
  MEDICOS ||--o{ CONSULTAS : "atiende"
  CONSULTAS ||--o{ RECETAS : "genera"
  MEDICAMENTOS ||--o{ RECETAS : "se incluye en"
  MEDICAMENTOS ||--o{ INTERACCIONES : "participa en"
  MEDICAMENTOS ||--o{ CONTRAINDICACIONES : "tiene"

  PACIENTES {
    int id_paciente PK
    string nombre
    int edad
    string genero
    string condiciones_previas
  }
  MEDICOS {
    int id_medico PK
    string nombre
    string especialidad
  }
  MEDICAMENTOS {
    int id_medicamento PK
    string principio_activo
    string nombre_comercial
  }
  CONSULTAS {
    int id_consulta PK
    int id_paciente FK
    int id_medico FK
    date fecha
    string diagnostico
  }
  RECETAS {
    int id_receta PK
    int id_consulta FK
    int id_medicamento FK
    string dosis
  }
```
