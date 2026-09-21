FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PROJECTS_ROOT=/projects \
    DASHBOARD_DB_PATH=/data/dashboard.db \
    WATCHER_MODE=polling

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /data /projects

EXPOSE 5050

CMD ["python", "app.py"]
