FROM python:3.11-slim

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY main/chat_service/requirements.txt requirements.txt

# Instalar dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar todo o código do projeto (incluindo main/__init__.py)
COPY main/__init__.py /app/main/__init__.py
COPY main/app/ /app/main/app/
COPY main/chat_service/src/ /app/main/chat_service/src/

# Definir PYTHONPATH
ENV PYTHONPATH=/app

# Expor porta
EXPOSE 8002

# Comando padrão
CMD ["uvicorn", "main.app.chat_main:app", "--host", "0.0.0.0", "--port", "8002"]
