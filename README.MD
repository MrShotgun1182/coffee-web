# Coffee Web

## Local development

Install Docker with Docker Compose v2. From the repository root:

```sh
cp .env.example .env
docker compose up --build -d
docker compose exec web python manage.py migrate
```

Open [Coffee Web](http://127.0.0.1:8000/) locally. Set `WEB_PORT` in
`.env` if you need a different host port. Use the example credentials only
for local development. Compose starts Django after PostgreSQL accepts a
connection with the configured database credentials. PostgreSQL data is
stored in the Compose volume. The `POSTGRES_DB`, `POSTGRES_USER`, and
`POSTGRES_PASSWORD` values initialize an empty volume. To change them for
an existing database, update the database itself before changing `.env`.

The Docker image builds Tailwind from the locked npm dependencies and
includes `static/css/output.css`. After changing template classes or
frontend sources, regenerate the stylesheet with `docker compose up --build -d`.

```sh
docker compose exec web python manage.py check
docker compose exec web python manage.py test
docker compose down
```

See the [requirements](documents/srs.md) and
[architecture guide](documents/django-architecture-guide-v3.md) for the application design.
