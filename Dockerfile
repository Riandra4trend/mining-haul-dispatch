# One image serves the API and the built web app. Not started by the prototype's own tooling.

FROM node:24-slim AS web
WORKDIR /repo
COPY package.json ./
COPY web/package.json web/package-lock.json ./web/
RUN npm --prefix web ci --no-audit --no-fund
COPY web ./web
RUN npm --prefix web run build

FROM python:3.12-slim AS app
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    APP_ENV=production \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    WEB_DIST=/repo/web/dist \
    DATA_DIR=/repo/data
WORKDIR /repo
RUN pip install --no-cache-dir uv==0.12.23
COPY pyproject.toml uv.lock .python-version package.json ./
COPY core ./core
COPY api ./api
RUN uv sync --frozen --no-dev --no-editable
COPY --from=web /repo/web/dist ./web/dist
COPY docs/results ./docs/results
RUN useradd --create-home haul && mkdir -p /repo/data && chown haul /repo/data
USER haul
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["/repo/.venv/bin/uvicorn", "haul_api.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
