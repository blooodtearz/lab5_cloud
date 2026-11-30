FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 5000
# 2 workers x 4 threads; each worker creates its own MongoClient (no --preload)
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "--threads", "4", "app:app"]
