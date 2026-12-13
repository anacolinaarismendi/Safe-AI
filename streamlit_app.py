"""
Punto de entrada para Streamlit Community Cloud — Safe-AI
=========================================================
Prototipo educativo con datos sintéticos.
Permite a plataformas como Streamlit Cloud detectar y ejecutar
automáticamente la aplicación sin configuraciones complejas de ruta.
"""

import runpy
import sys
from pathlib import Path

# Asegurar que la raíz del proyecto esté en sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Ejecutar la aplicación principal del prototipo
if __name__ == "__main__":
    app_path = ROOT_DIR / "prototype" / "app.py"
    runpy.run_path(str(app_path), run_name="__main__")
