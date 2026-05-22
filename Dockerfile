FROM python:3.13-alpine

ENV PATH="${PATH}:/root/.local/bin"

COPY ./src /app/src
COPY migrations /app/migrations
COPY alembic.ini /app/
COPY requirements.txt /app/
COPY main.py /app/
COPY __init__.py /app/
COPY start.sh /app/

ENV PYTHONPATH=/app
WORKDIR /app

RUN pip install --no-cache-dir -r requirements.txt
RUN mkdir -p /app/media/post_images
RUN chmod +x ./start.sh

EXPOSE 8000
