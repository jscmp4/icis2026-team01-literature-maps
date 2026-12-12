# Milestone 2: the public copy with live runs. Same server as Dockerfile.static, plus the
# pipeline (app/backend, prompts) and the bge-small embedding model baked in at build time.
# Keys are never in the image: OPENALEX_API_KEY and OPENROUTER_API_KEY come from Fly secrets.
# Build context = repo root, with deploy/Dockerfile.dockerignore (see deploy/README.md).
FROM python:3.12-slim AS runs
WORKDIR /stage
COPY app/runs/ runs/
COPY deploy/public_runs.txt deploy/pick_runs.py ./
RUN python pick_runs.py public_runs.txt runs out

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 HF_HUB_DISABLE_TELEMETRY=1
WORKDIR /srv
COPY app/backend/requirements.txt app/backend/requirements.txt
RUN pip install -r app/backend/requirements.txt
COPY app/__init__.py app/__init__.py
COPY app/backend/ app/backend/
COPY prompts/ prompts/
# Download BAAI/bge-small-en-v1.5 into data/cache/models now, so a run never waits for it.
RUN python -c "from app.backend.embed import _get_model; m = _get_model(); print('model ok', len(list(m.query_embed(['test']))[0]))"
COPY app/web/ app/web/
COPY app/fixtures/sample_run.json app/fixtures/sample_run.json
COPY --from=runs /stage/out/ app/runs/
COPY deploy/public_server.py deploy/public_runs.txt deploy/
RUN useradd --uid 10001 --create-home web && chown -R web /srv/data
USER web
# After the bake: never fetch models at run time. LLM_BACKEND is forced again by the server.
ENV PUBLIC_MODE=1 LLM_BACKEND=openrouter HF_HUB_OFFLINE=1 PORT=8080
EXPOSE 8080
CMD ["python", "deploy/public_server.py", "--host", "0.0.0.0", "--port", "8080"]
