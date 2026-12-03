ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY palimpsest ./palimpsest
COPY tests ./tests
# Default action: run the full test-suite for this release.
CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"]
