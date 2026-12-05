# Coffee Web

## Local development

Install Docker with Docker Compose v2. From the repository root:

```sh
cp .env.example .env
docker compose up --build -d
docker compose exec web python manage.py migrate
```

Open [the Django scaffold](http://127.0.0.1:8000/) locally. Set `WEB_PORT` in
`.env` if you need a different host port. Use the example credentials only
for local development. PostgreSQL data is stored in the Compose volume.

```sh
docker compose exec web python manage.py check
docker compose exec web python manage.py test
docker compose down
```

See the [requirements](documents/srs.md) and
[architecture guide](documents/django-architecture-guide-v3.md) for the application design.
