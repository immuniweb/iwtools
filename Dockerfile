FROM python:3.12-alpine

WORKDIR /app/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apk upgrade --no-cache

COPY iwtools/requirements.txt /app/

RUN python -m pip install --upgrade "pip>=26.2.0" && \
    python -m pip install -r requirements.txt && \
    python -m pip check && \
    python -m pip uninstall -y pip

COPY iwtools/ /app/

RUN chmod -R go-w /app/ && \
    adduser --no-create-home --disabled-password --gecos "" --uid 1001 iwtools

USER iwtools

ENTRYPOINT ["./iwtools.py"]
