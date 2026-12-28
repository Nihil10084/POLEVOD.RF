FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
LABEL org.opencontainers.image.source="https://github.com/Nihil10084/POLEVOD.RF"
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
RUN useradd --create-home --uid 10001 appuser
COPY projects/ ./projects/
COPY modules/ ./modules/
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s \
    CMD python -c "import http.client as h; c=h.HTTPConnection('127.0.0.1', 8000, timeout=2); c.request('GET', '/health'); assert c.getresponse().status==200"
CMD ["python", "-m", "projects.src.app"]
