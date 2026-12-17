# OOPsVerse Vercel deployment fix

## What was changed
- Added `.python-version` = Python 3.12 for Vercel's current Python runtime.
- Kept a root-level `wsgi.py` exporting the Flask object as `app`, which Vercel's Flask detection supports.
- Updated `vercel.json` to keep deployment bundle exclusions while letting Vercel auto-detect Flask.
- Vercel defaults now prefer Resend email and Supabase Storage rather than console email/local filesystem.
- Production startup rejects missing secret/admin/database configuration and rejects SQLite as the Vercel database.
- Sample student roster seeding is disabled by default, including Vercel cold starts.

## Required Vercel environment variables
Set these in Vercel Dashboard -> Project -> Settings -> Environment Variables (Production and Preview as needed):

- `FLASK_ENV=production`
- `SECRET_KEY` (long random secret, never use a sample value)
- `DATABASE_URL` (Supabase PostgreSQL connection string; use SSL and URL-encode special password characters)
- `ADMIN_EMAIL`
- `ADMIN_PASSWORD` (strong password satisfying OOPsVerse password policy)
- `MAIL_BACKEND=resend`
- `RESEND_API_KEY`
- `RESEND_FROM_EMAIL` (verified sender address)
- `STORAGE_BACKEND=supabase`
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_AVATAR_BUCKET=oopsverse-avatars`
- `SUPABASE_BACKGROUND_BUCKET=oopsverse-backgrounds`
- `COMPILER_PROVIDER`, `COMPILER_API_URL`, and `COMPILER_API_KEY` according to your chosen compiler provider

Do not set `DATABASE_URL` to SQLite on Vercel. Serverless filesystem storage is not persistent.

## Supabase setup
1. Create the PostgreSQL database and copy its connection URI to `DATABASE_URL`.
2. Create private Storage buckets named `oopsverse-avatars` and `oopsverse-backgrounds`.
3. Use the server-side service role key only as a Vercel environment variable. Never expose it in frontend JavaScript.

## First deployment / database initialization
The existing Vercel bootstrap creates missing schema tables and seeds the curriculum on a cold start. It provisions the main admin only if `ADMIN_EMAIL` and `ADMIN_PASSWORD` are set, and no longer seeds demo student enrollments unless `SEED_SAMPLE_ROSTER=true` is explicitly set.

For a production database, take a backup before deploying schema changes. Review the migration files and run migrations against Supabase using a trusted local environment before opening the site to users.

## Test and deploy
1. Upload this cleaned project to GitHub (do not upload `.env` or `.venv`).
2. Import the repository into Vercel and set the environment variables above.
3. Deploy.
4. Check `/health`, then test homepage, student registration/email verification, login, faculty/admin login, lesson pages, quiz submission, image upload, and Java compiler.
5. If any route returns an error, use Vercel -> Deployments -> Functions/Runtime Logs and inspect the full traceback.

## Important
This package is source/configuration patched, not a verified live deployment. A Vercel deployment and end-to-end tests require your own Vercel, Supabase, Resend, and compiler credentials.
