FROM python:3.14-slim As builder
WORKDIR /build
COPY requirements.txt .

RUN pip install \
    --no-cache-dir \
    --prefix=/install \
    -r requirements.txt


FROM python:3.14-slim As runtime-base

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --gid 10001 devblog && \
    useradd \
    --uid 10001 \
    --gid 10001 \
    --no-create-home \
    --shell /usr/sbin/nologin \
    devblog

COPY --from=builder /install /usr/local
COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini .

EXPOSE 8000

USER 10001:10001

HEALTHCHECK \
    --interval=30s \
    --timeout=5s \
    --start-period=30s \
    --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).close()"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


FROM runtime-base AS test

USER 0:0

COPY requirements.txt .
COPY requirements-test.txt .
COPY .coveragerc .

RUN pip install \
    --no-cache-dir \
    -r requirements-test.txt

HEALTHCHECK NONE

CMD ["python", "-m", "pytest"]

FROM runtime-base AS runtime
