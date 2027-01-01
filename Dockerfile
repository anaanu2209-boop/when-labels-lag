FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
WORKDIR /lab
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
COPY data/ data/
COPY server.py lab.py test_project.py ./
COPY public/ public/
USER 10001:10001
RUN python -m unittest
EXPOSE 8000
CMD ["gunicorn","--workers","2","--bind","0.0.0.0:8000","server:app"]
