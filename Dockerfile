FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=10000
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 forwardfilter
COPY app.py parser.py metadata.py verify.py tracker.py index.html ./
ENV FORWARDFILTER_DB=/home/forwardfilter/demo.sqlite3
USER forwardfilter
EXPOSE 10000
CMD ["sh", "-c", "exec uvicorn app:app --host 0.0.0.0 --port \"$PORT\" --no-access-log"]
