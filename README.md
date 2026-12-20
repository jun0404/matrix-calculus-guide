# The Mathematics of Machine Learning

A study guide from matrix calculus to deep learning theory. Static site, no build step.

## Saving progress to Supabase (optional)

Finished modules, solved problems and the last reading spot are kept in the browser. When Supabase is set up, a reader can sign in with email (Settings sheet, "Cloud sync") and the same marks are saved to their account and follow them to other devices.

1. In the Supabase SQL editor, run [`supabase/schema.sql`](supabase/schema.sql). It creates `public.study_progress` with row level security, so each user only reads and writes their own row.
2. In Supabase, Authentication > URL Configuration: set the Site URL to `https://mathematics-of-machine-learning.vercel.app` and add it to the Redirect URLs. Email sign-in is on by default.
3. Optional: in Authentication > Email Templates > Magic Link, add `{{ .Token }}` so the email also carries a code. Then a link opened on another device is not needed: type the code on the page instead.
4. In Vercel, Project settings > Environment Variables, add `SUPABASE_URL` (`https://<project>.supabase.co`) and `SUPABASE_ANON_KEY` (the anon or publishable key), then redeploy.

`api/config.js` hands these two public values to the page. Without them the site works as before, with browser storage only. Never put the service role key here.

## Revising the content

The chapters are being rewritten so that a reader can follow every step. The rules, the checks and the progress table are in [`docs/revision-standard.md`](docs/revision-standard.md) and [`docs/revision-progress.md`](docs/revision-progress.md). `tools/` holds the scripts that convert a chapter to editable text and verify a revised chapter before it is published. Neither folder is deployed.
