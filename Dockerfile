# Multi-stage Dockerfile - more stable for Windows Docker Desktop

# Stage 1: Build Frontend
FROM node:18-slim AS frontend-build

WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci --legacy-peer-deps --only=production && npm cache clean --force

COPY frontend/ ./
RUN npm run build && ls -la build/

# Stage 2: Backend with Frontend
FROM python:3.11-slim

WORKDIR /app

# Install Python dependencies
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt && \
    pip cache purge

# Copy backend code
COPY backend/ ./backend/

# Copy data
COPY Data/ ./Data/

# Copy built frontend from stage 1
COPY --from=frontend-build /build/build ./frontend/build

# Expose port
EXPOSE 8000

# Run the application
WORKDIR /app/backend
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
