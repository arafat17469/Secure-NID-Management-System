FROM node:24-bookworm-slim AS ui
WORKDIR /web
COPY web/package*.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY requirements*.txt ./
RUN pip install --no-cache-dir -r requirements-web.txt && useradd -m nexus
COPY portal portal
COPY registry registry
COPY nexus nexus
COPY manage.py .
COPY --from=ui /web/out web/out
ENV DJANGO_SETTINGS_MODULE=nexus.settings PYTHONDONTWRITEBYTECODE=1
RUN mkdir webstatic && chown nexus webstatic
USER nexus
CMD ["sh","-ec","python manage.py migrate --noinput && python manage.py collectstatic --noinput && exec gunicorn portal.wsgi:application -b 0.0.0.0:8000 -w 2"]
