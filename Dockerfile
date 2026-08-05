FROM python:3.11.9-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends     build-essential     && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.11.9-slim AS runner
RUN groupadd -g 10001 appgroup &&     useradd -r -u 10001 -g appgroup -d /app -s /sbin/nologin -c "Application User" appuser
WORKDIR /app
COPY --chown=appuser:appgroup --from=builder /root/.local /app/.local
COPY --chown=appuser:appgroup app/ /app/app/
ENV PATH=/app/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PORT=8000
ENV ENV=production
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3   CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)" || exit 1
USER appuser
LABEL org.opencontainers.image.title="sentinel-demo-service"       org.opencontainers.image.version="1.0.0"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
