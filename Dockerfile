FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates && \
    rm -rf /var/lib/apt/lists/*

COPY certs/AU-root.crt /usr/local/share/ca-certificates/au-root.crt

RUN update-ca-certificates

COPY requirements.txt /app/

RUN pip install -r requirements.txt

COPY . /app

CMD ["python","main.py"]
