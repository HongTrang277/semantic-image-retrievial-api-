FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create vector database directory
RUN mkdir -p __vector_db

# Expose port
EXPOSE 8386

# Run the application with 4 workers
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8386", "--workers", "4"]

