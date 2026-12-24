FROM python:3.13-slim

# The font for --title
RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY mosavid ./mosavid
RUN pip install --no-cache-dir .

# Mount your files here: docker run --rm -v "$PWD:/work" mosavid image -i photo.jpg
WORKDIR /work
ENTRYPOINT ["mosavid"]
