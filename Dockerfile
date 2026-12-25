FROM python:3.14-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py store.py ./
COPY static ./static
COPY migrations ./migrations

ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION HOST=0.0.0.0
USER 1000
EXPOSE 8000
CMD ["python", "app.py"]
