FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/ner_service /app/services/ner_service
EXPOSE 8090
CMD ["uvicorn","services.ner_service.app:app","--host","0.0.0.0","--port","8090"]
