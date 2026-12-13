"""
Módulo de Detección de Señales de Farmacovigilancia (PRR / ROR) — Safe-AI
=========================================================================
Utilidades de análisis de desproporcionalidad para el siguiente paso del proyecto
con datos reales de FAERS (OpenFDA):
- PRR (Proportional Reporting Ratio)
- ROR (Reporting Odds Ratio) con intervalo de confianza del 95%
- Estadístico Chi-cuadrado (con corrección de Yates) y criterio estándar de señal
  de Evans (n >= 3, PRR >= 2.0, chi2 >= 4.0).

Nota: En farmacovigilancia real, la tabla 2x2 (a, b, c, d) debe construirse sobre
los conteos poblacionales completos de FAERS (no solo sobre una muestra filtrada).

Autor: Safe-AI
"""

import math
from typing import Any


def compute_prr_ror(a: int, b: int, c: int, d: int) -> dict[str, Any]:
    """Calcula PRR, ROR, IC 95% y chi-cuadrado a partir de una tabla de contingencia 2x2.

    Tabla 2x2 estándar de farmacovigilancia:
        - a: reportes con el fármaco de interés Y la reacción adversa de interés
        - b: reportes con el fármaco de interés y OTRAS reacciones adversas
        - c: reportes con OTROS fármacos Y la reacción adversa de interés
        - d: reportes con OTROS fármacos y OTRAS reacciones adversas

    Lanza ValueError si algún conteo es negativo o si las celdas obligatorias son cero.
    """
    if any(v < 0 for v in (a, b, c, d)):
        raise ValueError("Todos los conteos de la tabla 2x2 (a, b, c, d) deben ser >= 0.")
    if a == 0 or b == 0 or c == 0 or d == 0:
        raise ValueError("Las cuatro celdas (a, b, c, d) deben ser > 0 para calcular PRR y ROR sin división por cero.")

    prr = (a / (a + b)) / (c / (c + d))
    ror = (a * d) / (b * c)

    # Error estándar en escala logarítmica para IC 95%
    se_ln_ror = math.sqrt((1 / a) + (1 / b) + (1 / c) + (1 / d))
    ror_ci_low = math.exp(math.log(ror) - 1.96 * se_ln_ror)
    ror_ci_high = math.exp(math.log(ror) + 1.96 * se_ln_ror)

    se_ln_prr = math.sqrt((1 / a) - (1 / (a + b)) + (1 / c) - (1 / (c + d)))
    prr_ci_low = math.exp(math.log(prr) - 1.96 * se_ln_prr)
    prr_ci_high = math.exp(math.log(prr) + 1.96 * se_ln_prr)

    # Chi-cuadrado con corrección de continuidad de Yates
    n_total = a + b + c + d
    numerador = n_total * (max(abs(a * d - b * c) - n_total / 2.0, 0.0) ** 2)
    denominador = (a + b) * (c + d) * (a + c) * (b + d)
    chi2_yates = numerador / denominador

    # Criterios clásicos de Evans para señal de desproporcionalidad
    is_signal = (a >= 3) and (prr >= 2.0) and (chi2_yates >= 4.0) and (ror_ci_low > 1.0)

    return {
        "a": a,
        "b": b,
        "c": c,
        "d": d,
        "prr": round(prr, 4),
        "prr_ci_95": (round(prr_ci_low, 4), round(prr_ci_high, 4)),
        "ror": round(ror, 4),
        "ror_ci_95": (round(ror_ci_low, 4), round(ror_ci_high, 4)),
        "chi2_yates": round(chi2_yates, 4),
        "is_signal": is_signal,
    }
