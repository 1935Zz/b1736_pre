FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gfortran \
    build-essential \
    libgeos-dev \
    libproj-dev \
    proj-bin \
    proj-data \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Default to bash shell for development
CMD ["/bin/bash"]