export type Language = "es" | "en" | "de";

export interface Translations {
  nav: {
    problem: string;
    solution: string;
    compliance: string;
    target: string;
    contact: string;
  };
  hero: {
    badge: string;
    titleStart: string;
    titleHighlight: string;
    titleEnd: string;
    subtitle: string;
    ctaPrimary: string;
    ctaSecondary: string;
    stat1Number: string;
    stat1Label: string;
    stat2Number: string;
    stat2Label: string;
    stat3Number: string;
    stat3Label: string;
  };
  problem: {
    tag: string;
    title: string;
    subtitle: string;
    card1: {
      tag: string;
      title: string;
      desc: string;
      metric: string;
    };
    card2: {
      tag: string;
      title: string;
      desc: string;
      metric: string;
    };
    card3: {
      tag: string;
      title: string;
      desc: string;
      metric: string;
    };
  };
  solution: {
    tag: string;
    title: string;
    subtitle: string;
    benefit1Title: string;
    benefit1Desc: string;
    benefit2Title: string;
    benefit2Desc: string;
    benefit3Title: string;
    benefit3Desc: string;
    mockup: {
      headerBadge: string;
      patientName: string;
      patientAge: string;
      ehrSystem: string;
      activeRxLabel: string;
      activeDrug1: string;
      activeDrug1Dose: string;
      newRxLabel: string;
      searchPlaceholder: string;
      prescribingDrug: string;
      prescribingDose: string;
      alertBadge: string;
      alertTitle: string;
      alertDesc1: string;
      alertDrugTaken: string;
      alertDesc2: string;
      alertDrugNew: string;
      alertDesc3: string;
      actionCancel: string;
      actionAlternatives: string;
      statusSafe: string;
    };
  };
  compliance: {
    tag: string;
    title: string;
    subtitle: string;
    privacyTitle: string;
    privacyDesc: string;
    gdprTitle: string;
    gdprDesc: string;
    fdaEmaTitle: string;
    fdaEmaDesc: string;
    fhirTitle: string;
    fhirDesc: string;
  };
  target: {
    tag: string;
    title: string;
    subtitle: string;
    primaryCare: {
      title: string;
      role: string;
      desc: string;
      feature: string;
    };
    emergency: {
      title: string;
      role: string;
      desc: string;
      feature: string;
    };
    directors: {
      title: string;
      role: string;
      desc: string;
      feature: string;
    };
  };
  footer: {
    tagline: string;
    ctaCardTitle: string;
    ctaCardSubtitle: string;
    contactBtn: string;
    rights: string;
    privacy: string;
    terms: string;
    security: string;
  };
}

export const translations: Record<Language, Translations> = {
  es: {
    nav: {
      problem: "El Contexto",
      solution: "Prototipo",
      compliance: "Arquitectura",
      target: "Casos de Estudio",
      contact: "Abrir Demo",
    },
    hero: {
      badge: "Prototipo Técnico con Datos Sintéticos — No es un producto clínico",
      titleStart: "Prototipo de reglas de",
      titleHighlight: "seguridad farmacológica",
      titleEnd: "para exploración técnica.",
      subtitle:
        "Safe-AI es un prototipo educativo construido con datos sintéticos que demuestra un motor determinista de interacciones, API FastAPI, HL7 FHIR CDS Hooks y exploración inicial de OpenFDA FAERS.",
      ctaPrimary: "Explorar Demo en Streamlit",
      ctaSecondary: "Ver Simulador de Reglas",
      stat1Number: "SQLite",
      stat1Label: "Motor de reglas determinista",
      stat2Number: "FHIR",
      stat2Label: "Endpoints CDS Hooks de demo",
      stat3Number: "FAERS",
      stat3Label: "Siguiente paso: PRR / ROR",
    },
    problem: {
      tag: "Motivación del Prototipo",
      title: "Por qué modelar reglas de polifarmacia en un entorno simulado",
      subtitle:
        "El proyecto modela un caso de estudio ficticio (FritzeFriends) para diseñar una arquitectura reproducible de verificación de interacciones medicamentosas.",
      card1: {
        tag: "Complejidad Combinatoria",
        title: "Cruce de Múltiples Fármacos",
        desc: "Al prescribir 5 o más medicamentos simultáneos es necesario revisar todos los pares posibles frente a interacciones y contraindicaciones conocidas.",
        metric: "10 pares en 5 fármacos",
      },
      card2: {
        tag: "Polifarmacia Simulada",
        title: "Cohorte Sintética de Prueba",
        desc: "El generador sintético crea perfiles de pacientes con distintas combinaciones de fármacos y comorbilidades para probar las reglas de forma reproducible.",
        metric: "300 pacientes sintéticos",
      },
      card3: {
        tag: "Diseño de Ingeniería",
        title: "Reglas Deterministas vs. ML",
        desc: "Las interacciones conocidas deben resolverse mediante reglas deterministas explícitas; la detección estadística de señales sobre datos reales (FAERS) requiere métricas como PRR y ROR.",
        metric: "API + Tests + Docker + CI",
      },
    },
    solution: {
      tag: "Arquitectura del Prototipo",
      title: "Motor determinista de reglas expuesto vía API y CDS Hooks",
      subtitle:
        "Safe-AI combina una base de reglas SQLite, endpoints FastAPI compatibles con el formato HL7 CDS Hooks y una interfaz de demostración con datos sintéticos.",
      benefit1Title: "Verificación conmutativa de pares",
      benefit1Desc:
        "Consulta la tabla de interacciones independientemente del orden de los principios activos y distingue conflictos con medicación previa.",
      benefit2Title: "Contraindicaciones y alternativas del catálogo",
      benefit2Desc:
        "Cruza principios activos contra comorbilidades registradas en la base de prueba y muestra alternativas configuradas en el catálogo.",
      benefit3Title: "Siguiente paso con datos reales: OpenFDA FAERS",
      benefit3Desc:
        "Incluye un extractor de reportes públicos de OpenFDA y utilidades de cálculo de PRR y ROR para análisis de desproporcionalidad.",
      mockup: {
        headerBadge: "Simulador Interactivo — Datos Sintéticos",
        patientName: "Paciente Sintético #101",
        patientAge: "68 años",
        ehrSystem: "Demo EHR Simulado (Safe-AI)",
        activeRxLabel: "Medicación Activa (Simulada):",
        activeDrug1: "Aspirina (Ácido Acetilsalicílico)",
        activeDrug1Dose: "100 mg / 24h",
        newRxLabel: "Prescribir Nuevo Fármaco (Prueba):",
        searchPlaceholder: "Buscando en catálogo local...",
        prescribingDrug: "Warfarina Sódica",
        prescribingDose: "5 mg vía oral",
        alertBadge: "REGLA GRAVE • DEMO",
        alertTitle: "ALERTA DE REGLA: INTERACCIÓN DE SANGRADO",
        alertDesc1: "En este escenario simulado el paciente registra",
        alertDrugTaken: "Aspirina",
        alertDesc2: ". La combinación con",
        alertDrugNew: "Warfarina",
        alertDesc3:
          "figura en la tabla de interacciones con riesgo elevado de hemorragia gastrointestinal o intracraneal.",
        actionCancel: "Descartar en Simulación",
        actionAlternatives: "Ver Notas del Catálogo",
        statusSafe: "Simulación de alerta de regla activa",
      },
    },
    compliance: {
      tag: "Arquitectura & Alcance",
      title: "Principios de diseño técnico y límites del prototipo",
      subtitle:
        "Safe-AI es un prototipo de software con datos sintéticos sin certificación sanitaria. Su arquitectura adopta buenas prácticas de diseño y estándares abiertos.",
      privacyTitle: "Solo Datos Sintéticos",
      privacyDesc: "No procesa ni almacena datos de pacientes reales; toda la cohorte local es generada sintéticamente para pruebas.",
      gdprTitle: "Enfoque Human-in-the-Loop",
      gdprDesc: "Diseñado únicamente como apoyo informativo en entornos de demostración, nunca para automatizar decisiones médicas.",
      fdaEmaTitle: "Roadmap OpenFDA FAERS",
      fdaEmaDesc: "Próxima etapa orientada a reportes públicos de farmacovigilancia y detección estadística de señales con PRR y ROR.",
      fhirTitle: "Formato HL7 CDS Hooks",
      fhirDesc: "Implementa los endpoints de descubrimiento e invocación `medication-prescribe` como ejercicio de interoperabilidad.",
    },
    target: {
      tag: "Escenarios de Demostración",
      title: "Casos de uso simulados en el prototipo",
      subtitle:
        "Perfiles conceptuales modelados en la documentación y en la cohorte sintética de Safe-AI.",
      primaryCare: {
        title: "Escenario Atención Primaria",
        role: "Caso de estudio simulado",
        desc: "Simulación de consultas con pacientes polimedicados sintéticos para probar la detección de conflictos con medicación crónica.",
        feature: "Cruce automático frente a medicación previa simulada",
      },
      emergency: {
        title: "Escenario Urgencias",
        role: "Caso de estudio simulado",
        desc: "Evaluación rápida vía API REST de combinaciones agudas y contraindicaciones fármaco-enfermedad sobre el catálogo local.",
        feature: "Respuestas estructuradas vía FastAPI y CDS Hooks",
      },
      directors: {
        title: "Analítica y Farmacovigilancia",
        role: "Exploración técnica",
        desc: "Notebooks ejecutables y métricas base para evolucionar del catálogo sintético hacia análisis real de señales en OpenFDA FAERS.",
        feature: "Cálculo reproducible de PRR y ROR",
      },
    },
    footer: {
      tagline:
        "Safe-AI: prototipo educativo de reglas farmacológicas, API HL7 CDS Hooks y farmacovigilancia exploratoria con datos sintéticos.",
      ctaCardTitle: "Explora el código y la documentación",
      ctaCardSubtitle:
        "Revisa el repositorio completo con los notebooks ejecutados, tests automatizados, Dockerfile y configuración de CI.",
      contactBtn: "Ver repositorio Safe-AI en GitHub",
      rights: "© 2026 Safe-AI — Prototipo educativo con licencia MIT.",
      privacy: "Datos Sintéticos",
      terms: "Licencia MIT",
      security: "No apto para uso clínico",
    },
  },
  en: {
    nav: {
      problem: "Context",
      solution: "Prototype",
      compliance: "Architecture",
      target: "Use Cases",
      contact: "Open Demo",
    },
    hero: {
      badge: "Technical Prototype with Synthetic Data — Not a Clinical Product",
      titleStart: "Pharmacological rules",
      titleHighlight: "safety prototype",
      titleEnd: "for technical exploration.",
      subtitle:
        "Safe-AI is an educational prototype built with synthetic data showcasing a deterministic interaction rule engine, FastAPI, HL7 FHIR CDS Hooks, and initial OpenFDA FAERS exploration.",
      ctaPrimary: "Explore Streamlit Demo",
      ctaSecondary: "View Rules Simulator",
      stat1Number: "SQLite",
      stat1Label: "Deterministic rule engine",
      stat2Number: "FHIR",
      stat2Label: "Demo CDS Hooks endpoints",
      stat3Number: "FAERS",
      stat3Label: "Next step: PRR / ROR",
    },
    problem: {
      tag: "Prototype Motivation",
      title: "Why model polypharmacy rules in a simulated environment",
      subtitle:
        "The project uses a fictional case study (FritzeFriends) to design a reproducible software architecture for drug-interaction checks.",
      card1: {
        tag: "Combinatorial Complexity",
        title: "Cross-Checking Multiple Drugs",
        desc: "Evaluating 5 or more concurrent medications requires checking every drug pair against known interaction and contraindication rules.",
        metric: "10 pairs in 5 drugs",
      },
      card2: {
        tag: "Simulated Polypharmacy",
        title: "Synthetic Test Cohort",
        desc: "A deterministic generator builds synthetic patient profiles with comorbidities and prescriptions for reproducible testing.",
        metric: "300 synthetic patients",
      },
      card3: {
        tag: "Engineering Design",
        title: "Deterministic Rules vs. ML",
        desc: "Known drug interactions belong in explicit deterministic rules; statistical signal detection on real FAERS data requires metrics like PRR and ROR.",
        metric: "API + Tests + Docker + CI",
      },
    },
    solution: {
      tag: "Prototype Architecture",
      title: "Deterministic rule engine exposed via REST API and CDS Hooks",
      subtitle:
        "Safe-AI combines a local SQLite rule catalog, FastAPI endpoints following HL7 CDS Hooks conventions, and an interactive synthetic-data demo.",
      benefit1Title: "Commutative pair verification",
      benefit1Desc:
        "Queries the interaction table regardless of medication order and distinguishes conflicts with prior active medications.",
      benefit2Title: "Catalog contraindications & alternatives",
      benefit2Desc:
        "Checks active ingredients against recorded comorbidities in the synthetic database and surfaces catalog notes.",
      benefit3Title: "Next step with real data: OpenFDA FAERS",
      benefit3Desc:
        "Includes a public OpenFDA report fetcher and PRR/ROR utilities for disproportionality signal detection.",
      mockup: {
        headerBadge: "Interactive Simulator — Synthetic Data",
        patientName: "Synthetic Patient #101",
        patientAge: "68 y/o",
        ehrSystem: "Simulated EHR Demo (Safe-AI)",
        activeRxLabel: "Active Medication (Simulated):",
        activeDrug1: "Aspirin (Acetylsalicylic Acid)",
        activeDrug1Dose: "100 mg / 24h",
        newRxLabel: "Prescribe New Medication (Test):",
        searchPlaceholder: "Searching local catalog...",
        prescribingDrug: "Warfarin Sodium",
        prescribingDose: "5 mg oral tablet",
        alertBadge: "SEVERE RULE • DEMO",
        alertTitle: "RULE ALERT: BLEEDING INTERACTION",
        alertDesc1: "In this simulated scenario the patient has active",
        alertDrugTaken: "Aspirin",
        alertDesc2: ". Co-administration with",
        alertDrugNew: "Warfarin",
        alertDesc3:
          "matches a severe interaction rule associated with elevated gastrointestinal or intracranial bleeding risk.",
        actionCancel: "Discard in Simulation",
        actionAlternatives: "View Catalog Notes",
        statusSafe: "Simulated rule alert active",
      },
    },
    compliance: {
      tag: "Architecture & Scope",
      title: "Engineering design principles and prototype boundaries",
      subtitle:
        "Safe-AI is a synthetic-data software prototype without medical certification. It is built for educational and architectural exploration.",
      privacyTitle: "Synthetic Data Only",
      privacyDesc: "No real patient records are processed or stored; all local patient records are synthetically generated.",
      gdprTitle: "Human-in-the-Loop Concept",
      gdprDesc: "Designed strictly as an informational demonstration prototype, never for automated medical decisions.",
      fdaEmaTitle: "OpenFDA FAERS Roadmap",
      fdaEmaDesc: "Planned evolution toward public pharmacovigilance reports and statistical signal detection via PRR and ROR.",
      fhirTitle: "HL7 CDS Hooks Format",
      fhirDesc: "Implements discovery and `medication-prescribe` hook payloads as an interoperability exercise.",
    },
    target: {
      tag: "Demonstration Scenarios",
      title: "Simulated use cases modeled in the prototype",
      subtitle:
        "Conceptual workflows represented in the documentation and synthetic test cohort of Safe-AI.",
      primaryCare: {
        title: "Primary Care Scenario",
        role: "Simulated case study",
        desc: "Simulates chronic poly-medicated synthetic patients to test detection of conflicts against existing medications.",
        feature: "Cross-check against simulated active medications",
      },
      emergency: {
        title: "Emergency Scenario",
        role: "Simulated case study",
        desc: "Tests REST API responses for acute drug combinations and drug-disease contraindications in the local catalog.",
        feature: "Structured JSON responses via FastAPI & CDS Hooks",
      },
      directors: {
        title: "Analytics & Pharmacovigilance",
        role: "Technical exploration",
        desc: "Executed notebooks and signal-detection helpers paving the way from synthetic data to real OpenFDA FAERS analysis.",
        feature: "Reproducible PRR & ROR computation",
      },
    },
    footer: {
      tagline:
        "Safe-AI: educational prototype for pharmacological rules, HL7 CDS Hooks API, and exploratory pharmacovigilance using synthetic data.",
      ctaCardTitle: "Explore the code and documentation",
      ctaCardSubtitle:
        "Browse the full repository with executed notebooks, automated tests, Docker setup, and CI pipeline.",
      contactBtn: "View Safe-AI repository on GitHub",
      rights: "© 2026 Safe-AI — Educational prototype under MIT License.",
      privacy: "Synthetic Data",
      terms: "MIT License",
      security: "Not for clinical use",
    },
  },
  de: {
    nav: {
      problem: "Kontext",
      solution: "Prototyp",
      compliance: "Architektur",
      target: "Szenarien",
      contact: "Demo öffnen",
    },
    hero: {
      badge: "Technischer Prototyp mit synthetischen Daten — Kein Medizinprodukt",
      titleStart: "Regelbasierter Prototyp für",
      titleHighlight: "Arzneimittelsicherheit",
      titleEnd: "zur technischen Erprobung.",
      subtitle:
        "Safe-AI ist ein Lernprototyp mit synthetischen Daten, der eine deterministische Regel-Engine, FastAPI, HL7 FHIR CDS Hooks und erste OpenFDA-FAERS-Auswertungen demonstriert.",
      ctaPrimary: "Streamlit-Demo öffnen",
      ctaSecondary: "Regelsimulator ansehen",
      stat1Number: "SQLite",
      stat1Label: "Deterministische Regel-Engine",
      stat2Number: "FHIR",
      stat2Label: "Demo-CDS-Hooks-Endpunkte",
      stat3Number: "FAERS",
      stat3Label: "Nächster Schritt: PRR / ROR",
    },
    problem: {
      tag: "Motivation des Prototyps",
      title: "Warum Polypharmazie-Regeln in einer Simulation modellieren",
      subtitle:
        "Das Projekt nutzt ein fiktives Szenario (FritzeFriends), um eine reproduzierbare Softwarearchitektur für Interaktionsprüfungen zu entwerfen.",
      card1: {
        tag: "Kombinatorik",
        title: "Abgleich mehrerer Wirkstoffe",
        desc: "Bei 5 oder mehr gleichzeitigen Medikamenten müssen alle Wirkstoffpaare gegen bekannte Interaktions- und Kontraindikationsregeln geprüft werden.",
        metric: "10 Paare bei 5 Wirkstoffen",
      },
      card2: {
        tag: "Simulierte Polypharmazie",
        title: "Synthetische Testkohorte",
        desc: "Ein Generator erzeugt synthetische Patientenprofile mit Vorerkrankungen und Rezepten für reproduzierbare Tests.",
        metric: "300 synthetische Patienten",
      },
      card3: {
        tag: "Software-Design",
        title: "Deterministische Regeln vs. ML",
        desc: "Bekannte Wechselwirkungen gehören in explizite Regeln; statistische Signalerkennung auf realen FAERS-Daten erfordert Kennzahlen wie PRR und ROR.",
        metric: "API + Tests + Docker + CI",
      },
    },
    solution: {
      tag: "Prototyp-Architektur",
      title: "Deterministische Regel-Engine über REST-API und CDS Hooks",
      subtitle:
        "Safe-AI kombiniert einen lokalen SQLite-Regelkatalog, FastAPI-Endpunkte im HL7-CDS-Hooks-Format und eine interaktive Demo auf synthetischen Daten.",
      benefit1Title: "Kommutative Paarprüfung",
      benefit1Desc:
        "Prüft die Interaktionstabelle unabhängig von der Reihenfolge der Wirkstoffe und unterscheidet Konflikte mit Vormedikation.",
      benefit2Title: "Kontraindikationen & Kataloghinweise",
      benefit2Desc:
        "Gleicht Wirkstoffe gegen Vorerkrankungen in der Testdatenbank ab und zeigt hinterlegte Alternativen.",
      benefit3Title: "Nächster Schritt mit realen Daten: OpenFDA FAERS",
      benefit3Desc:
        "Enthält einen Downloader für öffentliche OpenFDA-Berichte sowie Funktionen für PRR- und ROR-Berechnungen.",
      mockup: {
        headerBadge: "Interaktiver Simulator — Synthetische Daten",
        patientName: "Synthetischer Patient #101",
        patientAge: "68 Jahre",
        ehrSystem: "Simulierte EHR-Demo (Safe-AI)",
        activeRxLabel: "Aktive Medikation (Simuliert):",
        activeDrug1: "Aspirin (Acetylsalicylsäure)",
        activeDrug1Dose: "100 mg / 24h",
        newRxLabel: "Neues Medikament (Test):",
        searchPlaceholder: "Suche im lokalen Katalog...",
        prescribingDrug: "Warfarin-Natrium",
        prescribingDose: "5 mg Filmtablette",
        alertBadge: "SCHWERE REGEL • DEMO",
        alertTitle: "REGELWARNUNG: BLUTUNGSINTERAKTION",
        alertDesc1: "In diesem simulierten Szenario erhält der Patient",
        alertDrugTaken: "Aspirin",
        alertDesc2: ". Die gleichzeitige Gabe mit",
        alertDrugNew: "Warfarin",
        alertDesc3:
          "trifft auf eine schwere Interaktionsregel mit erhöhtem Risiko für gastrointestinale oder intrakranielle Blutungen.",
        actionCancel: "In Simulation verwerfen",
        actionAlternatives: "Kataloghinweise anzeigen",
        statusSafe: "Simulierte Regelwarnung aktiv",
      },
    },
    compliance: {
      tag: "Architektur & Grenzen",
      title: "Technische Designprinzipien und Grenzen des Prototyps",
      subtitle:
        "Safe-AI ist ein Software-Prototyp mit synthetischen Daten ohne medizinische Zulassung und dient ausschließlich zu Demonstrations- und Lernzwecken.",
      privacyTitle: "Nur synthetische Daten",
      privacyDesc: "Es werden keine echten Patientendaten verarbeitet oder gespeichert; alle lokalen Datensätze sind synthetisch.",
      gdprTitle: "Human-in-the-Loop-Prinzip",
      gdprDesc: "Ausschließlich als informativer Demonstrationsprototyp konzipiert, niemals für automatisierte medizinische Entscheidungen.",
      fdaEmaTitle: "OpenFDA-FAERS-Roadmap",
      fdaEmaDesc: "Nächster Entwicklungsschritt mit öffentlichen Pharmakovigilanz-Berichten und PRR/ROR-Signalerkennung.",
      fhirTitle: "HL7-CDS-Hooks-Format",
      fhirDesc: "Implementiert Discovery- und `medication-prescribe`-Endpunkte als Interoperabilitätsübung.",
    },
    target: {
      tag: "Demonstrationsszenarien",
      title: "Im Prototyp modellierte Anwendungsfälle",
      subtitle:
        "Konzeptionelle Abläufe in der Dokumentation und der synthetischen Testkohorte von Safe-AI.",
      primaryCare: {
        title: "Szenario Allgemeinmedizin",
        role: "Simuliertes Fallbeispiel",
        desc: "Simulation chronisch polymedikierter Patienten zum Testen von Konflikten mit bestehender Dauermedikation.",
        feature: "Abgleich mit simulierter Vormedikation",
      },
      emergency: {
        title: "Szenario Notaufnahme",
        role: "Simuliertes Fallbeispiel",
        desc: "Testet REST-API-Antworten für akute Wirkstoffkombinationen und Kontraindikationen aus dem lokalen Katalog.",
        feature: "Strukturierte Antworten über FastAPI & CDS Hooks",
      },
      directors: {
        title: "Analytik & Pharmakovigilanz",
        role: "Technische Erkundung",
        desc: "Ausgeführte Notebooks und Signalerkennungs-Funktionen als Basis für echte OpenFDA-FAERS-Analysen.",
        feature: "Reproduzierbare PRR- und ROR-Berechnung",
      },
    },
    footer: {
      tagline:
        "Safe-AI: Lernprototyp für pharmakologische Regeln, HL7-CDS-Hooks-API und explorative Pharmakovigilanz mit synthetischen Daten.",
      ctaCardTitle: "Code und Dokumentation erkunden",
      ctaCardSubtitle:
        "Entdecken Sie das Repository mit ausgeführten Notebooks, automatisierten Tests, Docker-Setup und CI-Pipeline.",
      contactBtn: "Safe-AI Repository auf GitHub ansehen",
      rights: "© 2026 Safe-AI — Lernprototyp unter MIT-Lizenz.",
      privacy: "Synthetische Daten",
      terms: "MIT-Lizenz",
      security: "Nicht für den klinischen Einsatz",
    },
  },
};
