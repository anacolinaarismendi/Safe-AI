"""
Pruebas Unitarias de Detección de Señales PRR / ROR (FAERS) — Safe-AI
=====================================================================
Verifica el cálculo de PRR, ROR, IC 95%, chi-cuadrado y validación de entradas.
"""

import pytest

from src.services.signal_detection import compute_prr_ror


def test_compute_prr_ror_detects_strong_signal():
    """Una desproporcionalidad marcada debe activar is_signal=True con PRR >= 2 y ROR IC95 > 1."""
    res = compute_prr_ror(a=120, b=880, c=400, d=98600)
    assert res["prr"] > 2.0
    assert res["ror"] > 2.0
    assert res["ror_ci_95"][0] > 1.0
    assert res["chi2_yates"] >= 4.0
    assert res["is_signal"] is True


def test_compute_prr_ror_no_signal_when_proportional():
    """Cuando la tasa del evento es igual en el fármaco y en el resto, PRR/ROR ~= 1 y no hay señal."""
    res = compute_prr_ror(a=10, b=990, c=1000, d=99000)
    assert abs(res["prr"] - 1.0) < 1e-4
    assert abs(res["ror"] - 1.0) < 1e-4
    assert res["is_signal"] is False


def test_compute_prr_ror_rejects_zero_or_negative_cells():
    """Debe lanzar ValueError ante conteos negativos o celdas en cero."""
    with pytest.raises(ValueError):
        compute_prr_ror(a=0, b=10, c=5, d=100)
    with pytest.raises(ValueError):
        compute_prr_ror(a=-1, b=10, c=5, d=100)
