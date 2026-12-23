FROM python:3.12-slim
WORKDIR  /code

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY streamlit_app.py .
COPY establecimientos-salud-publicos.csv .