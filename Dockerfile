# Dockerfile for Astriya FastAPI Backend

# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies required by pyswisseph
# This includes build-essential for compiling and wget for downloading the ephemeris files
RUN apt-get update && apt-get install -y build-essential wget && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container at /app
COPY ./requirements.txt /app/requirements.txt

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# The pyswisseph library needs the ephemeris files. 
# We download them into the default directory that the library checks.
# This avoids needing to download them every time the container starts.
RUN mkdir -p /root/.swisseph
RUN wget -O /root/.swisseph/sef_lunar.se1 ftp://ftp.astro.com/pub/swisseph/ephe/sef_lunar.se1
RUN wget -O /root/.swisseph/sepl_18.se1 ftp://ftp.astro.com/pub/swisseph/ephe/sepl_18.se1
RUN wget -O /root/.swisseph/seas_18.se1 ftp: //ftp.astro.com/pub/swisseph/ephe/seas_18.se1

# Copy the backend code into the container
COPY ./backend /app/backend

# Make port 8080 available to the world outside this container
EXPOSE 8080

# Define environment variables. 
# In a real deployment (e.g., Cloud Run), these would be set in the service configuration.
# The GOOGLE_APPLICATION_CREDENTIALS path will need to be mounted or set appropriately.
ENV GOOGLE_APPLICATION_CREDENTIALS /app/service-account.json

# Run uvicorn server
# The host 0.0.0.0 makes the server accessible from outside the container.
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]
