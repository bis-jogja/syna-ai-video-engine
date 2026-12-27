FROM node:24-bookworm-slim

ENV NODE_ENV=production
ENV VIRTUAL_ENV=/opt/whisper-venv
ENV PATH="/opt/whisper-venv/bin:${PATH}"
WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       ffmpeg \
       ca-certificates \
       fonts-dejavu-core \
       fontconfig \
       python3 \
       python3-venv \
    && python3 -m venv "$VIRTUAL_ENV" \
    && "$VIRTUAL_ENV/bin/pip" install --no-cache-dir --upgrade pip \
    && "$VIRTUAL_ENV/bin/pip" install --no-cache-dir openai-whisper \
    && rm -rf /var/lib/apt/lists/*

COPY package*.json ./
RUN npm install --omit=dev

COPY . .

EXPOSE 3002

CMD ["npm", "run", "doctor"]
