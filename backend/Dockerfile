FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libgomp1 \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN python -m pip install --no-deps \
    torch==2.15.0 \
    --index-url https://download.pytorch.org/whl/cpu

RUN python -m pip install -r requirements.txt \
    && python -m pip check

COPY . .

# Train the incident category classifier
RUN python -m ml.train_classifier

# Verify the generated model
RUN python -c "from ml.predict_category import load_model; load_model(); print('Classifier verified successfully')"

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]