FROM python:3.14-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 NOVA_HOME=/state
COPY requirements*.txt ./
RUN pip install --no-cache-dir -r requirements-models.txt && \
    useradd --create-home --uid 10001 nova && mkdir /state && chown nova /state
COPY backend backend
COPY frontend frontend
COPY .streamlit .streamlit
COPY data/documents data/documents
USER nova
CMD ["python", "-m", "uvicorn", "backend.main:create_app", "--factory", "--host", "0.0.0.0", "--no-access-log"]
