FROM docker.io/library/python:3.12-slim@sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217 AS build

WORKDIR /app
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    OPENBLAS_NUM_THREADS=1 \
    OMP_NUM_THREADS=1

COPY requirements.txt ./
RUN python -m venv /opt/venv && pip install --no-cache-dir -r requirements.txt

COPY spk/ spk/
COPY scripts/build_browser.py scripts/
COPY web/__init__.py web/analysis.py web/browser.py web/state.py web/
COPY models/model_card.json models/model_comparison.json models/rf_anxiety.joblib models/
COPY data/demo/demo_class_DUMMY.csv data/demo/
COPY data/synthetic/students_synthetic.csv data/synthetic/
RUN python scripts/build_browser.py

FROM docker.io/library/python:3.12-slim@sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217

WORKDIR /app
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    OPENBLAS_NUM_THREADS=1 \
    OMP_NUM_THREADS=1 \
    PORT=8000

COPY --from=build /opt/venv/ /opt/venv/
COPY --from=build /app/spk/ spk/
COPY --from=build /app/models/ models/
COPY --from=build /app/data/ data/
COPY --from=build /app/web/ web/
COPY web/app.py web/
COPY web/site/ web/site/
COPY web/templates/ web/templates/

USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ['PORT'] + '/healthz', timeout=3).close()"]

CMD ["sh", "-c", "exec python -m uvicorn web.app:app --host 0.0.0.0 --port \"$PORT\" --no-access-log"]
