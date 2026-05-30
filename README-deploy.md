Deployment notes

Quick local Docker test:

```bash
# build image
docker build -t lotr-quest .

# run container (sets a secret key and maps port)
docker run -p 8000:8000 -e SECRET_KEY='change-this-secret' lotr-quest

# open http://localhost:8000
```

Render / Heroku:
- Push to GitHub
- On Render create a Web Service, connect repo, let it build
- Set env var `SECRET_KEY` on the platform
- (Optional) use a managed Postgres and set `DATABASE_URL` or set `DB_PATH` if you prefer a persisted sqlite file mounted on the service.
