FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends imagemagick ca-certificates curl tzdata \
 && rm -rf /var/lib/apt/lists/*

# Supercronic: a cron runner built for containers (logs to stdout, keeps env vars).
# Releases: https://github.com/aptible/supercronic/releases
ARG SUPERCRONIC_VERSION=v0.2.51
ARG SUPERCRONIC_SHA256_amd64=cc232108374e8e2b537045f2d5eaa1229f619db314c3ba6a14d38b35dc0aa123
ARG SUPERCRONIC_SHA256_arm64=4ae22576a78223d8ccdf5f3b3660a5cbb5288416bf0ca96afc4a36d195932b94
RUN set -eu; \
    arch="$(dpkg --print-architecture)"; \
    case "$arch" in \
      amd64) sha="$SUPERCRONIC_SHA256_amd64" ;; \
      arm64) sha="$SUPERCRONIC_SHA256_arm64" ;; \
      *) echo "Unsupported architecture: $arch" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /usr/local/bin/supercronic \
      "https://github.com/aptible/supercronic/releases/download/${SUPERCRONIC_VERSION}/supercronic-linux-${arch}"; \
    echo "${sha}  /usr/local/bin/supercronic" | sha256sum -c -; \
    chmod +x /usr/local/bin/supercronic

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY dangerousbot.py dangerous_generator.py serpapi_image_search.py fake_lambda.py \
     noun-10K.txt dangerous.png Emulogic.ttf crontab ./

# local_settings.py is mounted at runtime (see compose.yaml); it is not baked into the image.
CMD ["supercronic", "/app/crontab"]
