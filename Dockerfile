# ---- Backend (FastAPI) ----

FROM python:3.11-slim as backend
WORKDIR /app
# Install git for pip install from git repos
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]

# ---- Frontend (React/Vite) ----
FROM node:20-slim AS frontend
WORKDIR /ui
COPY src/ui_moderne/package.json src/ui_moderne/package-lock.json ./
RUN npm install
COPY src/ui_moderne .
RUN npm run build

# ---- Final image ----
FROM backend AS final
COPY --from=frontend /ui/dist /app/ui_dist
# Optionally serve static files with FastAPI or nginx
# For FastAPI: mount /app/ui_dist as static
