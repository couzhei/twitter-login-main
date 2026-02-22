FROM python:3.12-slim-bookworm AS build

# Install necessary build dependencies
RUN apt-get update && \
    apt-get install --no-install-suggests --no-install-recommends --yes \
    librdkafka-dev bash curl build-essential && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy the necessary files for dependency installation
COPY scripts/worker/requirements.txt .

# Create virtual environment and install dependencies
RUN python -m venv /venv && \
    /venv/bin/pip install --no-cache-dir --upgrade pip && \
    /venv/bin/pip install --no-cache-dir -r requirements.txt

# Copy the application code after dependencies are installed
COPY scripts/worker/worker.py /app/

# Set the working directory
WORKDIR /app

# Command to run the worker
CMD ["../venv/bin/python", "worker.py"]