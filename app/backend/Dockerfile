FROM python:3.11-slim

# pango/cairo for weasyprint PDF export; curl for healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpango-1.0-0 libpangocairo-1.0-0 libcairo2 libgdk-pixbuf-2.0-0 \
        shared-mime-info fonts-dejavu-core curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Pre-create every volume mount point with appuser ownership — empty named
# volumes inherit ownership from the image directory on first mount.
RUN useradd -m appuser \
    && mkdir -p /data/raw-data /data/processed /data/config /data/logs /data/.cache \
    && chown -R appuser:appuser /data /app
USER appuser

ENV MEETINGMIND_DATA_DIR=/data \
    MEETINGMIND_CONFIG_DIR=/data/config \
    HF_HOME=/data/.cache/huggingface \
    PYTHONUNBUFFERED=1

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
