FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY resolveai resolveai
COPY static static
RUN useradd -m appuser
USER appuser
EXPOSE 8000
CMD ["uvicorn","resolveai.api:app","--host","0.0.0.0","--port","8000"]
