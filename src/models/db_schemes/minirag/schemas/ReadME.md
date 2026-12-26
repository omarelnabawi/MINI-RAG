

### Config

```bash
cp alembic.ini.example alembic.ini
```

- Update the `alembic.ini` with your database credentials (`sqlalchemy.url`)

```ini
sqlalchemy.url = postgresql+psycopg2://USER:PASSWORD@localhost:5432/minirag
```

