FROM python:3.13-slim

RUN apt-get update -qq && \
    apt-get install -y --no-install-recommends \
        build-essential \
        python3-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN python -m venv /app/venv
ENV PATH="/app/venv/bin:${PATH}"

# Installing dependencies into venv
COPY ./requirements /requirements
RUN pip install --upgrade pip wheel && \
    pip install --no-cache-dir -r /requirements/base.txt

# Copy source code
COPY . /app

# Run entrypoint
ENTRYPOINT ["/app/config/docker-entrypoint.sh"]

