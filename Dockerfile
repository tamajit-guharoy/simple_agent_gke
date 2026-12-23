# Image for simple_agent served with the ADK dev UI (adk web).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    GOOGLE_GENAI_USE_ENTERPRISE=FALSE

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

# adk web expects a folder that contains one sub-folder per agent.
COPY simple_agent/ /app/agents/simple_agent/

# Run as a non-root user; adk web writes its local state under the agents dir.
RUN useradd --create-home --uid 10001 appuser && chown -R appuser /app
USER 10001

EXPOSE 8000

# GOOGLE_API_KEY comes from a Kubernetes Secret (or `docker run -e`), never baked in.
CMD ["adk", "web", "--host", "0.0.0.0", "--port", "8000", "--no-reload", "/app/agents"]
