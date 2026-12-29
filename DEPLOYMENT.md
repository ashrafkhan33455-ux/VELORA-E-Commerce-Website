# VELORA hosted demonstration

Deploy the `render-demo` branch as a Render Python web service.

Build command:
```sh
pip install -r requirements-render.txt && python manage.py collectstatic --noinput
```

Start command:
```sh
python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1
```

Environment variables:
- `DJANGO_SETTINGS_MODULE=config.render_settings`
- `DJANGO_SECRET_KEY`: generate a private random value using the host's secret generator. Never commit it.
- `DATABASE_URL`: optional PostgreSQL connection URL. Leave unset for the temporary SQLite demonstration.

The source includes a sample catalog. A new database is seeded by the existing migrations. On a free service with SQLite, test accounts, orders, wishlist records and locally uploaded files can be lost when the instance sleeps, restarts or redeploys. Use test-only information. Payments are simulated; no money is collected. Custom product uploads need an external media storage service for reliable public serving. No public admin credentials are created.

For a persistent deployment, configure a maintained PostgreSQL database and suitable media storage, test the security configuration and establish backups. Follow the host's current terms and pricing.

Local development on the main branch is unchanged.
