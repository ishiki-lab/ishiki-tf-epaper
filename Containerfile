# ishiki-tf-epaper Containerfile (Podman)
# podman build -t ishikilab/ishiki-tf-epaper:0.0.1 -f Containerfile .
# podman run -it --rm --network=host --privileged --name ishiki-tf-epaper ishikilab/ishiki-tf-epaper:0.0.1

FROM docker.io/library/python:3.11-slim-bookworm

ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libtiff-dev \
    libjpeg-dev \
    libopenjp2-7-dev \
    zlib1g-dev \
    libfreetype6-dev \
    liblcms2-dev \
    libwebp-dev \
    tcl8.6-dev \
    tk8.6-dev \
    python3-tk \
    libharfbuzz-dev \
    libfribidi-dev \
    libxcb1-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt requirements.txt
RUN python3 -m pip install --no-cache-dir --upgrade pip setuptools \
    && python3 -m pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY ishiki-tf-epaper.py ishiki-tf-epaper.py
COPY font/ font/
COPY img/ img/

CMD ["python3", "ishiki-tf-epaper.py"]
