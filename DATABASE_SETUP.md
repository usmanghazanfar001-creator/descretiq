# Discretiq database setup (Vercel)

## Important: this Flask app needs PostgreSQL, not Upstash Redis

The project already contains a database abstraction in `database.py`:
- SQLite for local development.
- PostgreSQL when `DATABASE_URL` is set.
- The `history` table and `log_history()` / `get_history()` functions already exist.

The Upstash Redis variables (`KV_REST_API_URL`, `KV_REST_API_TOKEN`, `KV_URL`, `REDIS_URL`) are not a PostgreSQL `DATABASE_URL`. Do not paste one of those values into `DATABASE_URL`; the application uses SQL and `psycopg2`, not Redis commands.

## Configure persistent storage on Vercel

1. Create a PostgreSQL database using Neon or Supabase (or another hosted PostgreSQL provider).
2. Copy its PostgreSQL connection string. It should begin with `postgresql://` or `postgres://`.
3. In Vercel, open the Discretiq project → Settings → Environment Variables.
4. Add `DATABASE_URL` with that PostgreSQL connection string for Production and Preview.
5. Ensure `requirements.txt` includes `psycopg2-binary` (already present).
6. Redeploy the project. On startup, the app initializes the schema.
7. Test by signing in, performing a calculation, and visiting `/history`.

## Local development

Keep `DATABASE_URL` unset to use the local SQLite database, or set it to a PostgreSQL connection string to test PostgreSQL locally. Never commit real credentials or expose them in frontend JavaScript.

## Existing Upstash variables

You can leave the Upstash variables in Vercel if another feature uses them. They do not enable this app's SQL database by themselves.
