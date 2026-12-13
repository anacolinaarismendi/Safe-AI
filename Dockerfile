# Dockerfile — Safe-AI (Prototipo con datos sintéticos)
FROM python:3.12-slim

# Evitar generación de bytecode y buffer en stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Instalar dependencias de compilación mínimas
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código del proyecto
COPY . .

# Regenerar el pipeline serializado con la versión exacta de scikit-learn del contenedor
RUN python src/train_model.py

# Exponer puertos para Streamlit (8501) y FastAPI (8000)
EXPOSE 8501 8000

# Por defecto arrancar el prototipo Streamlit
CMD ["streamlit", "run", "prototype/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
