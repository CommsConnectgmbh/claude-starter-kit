---
name: app-security-check
description: "Check your OWN app's source code against the ten holes that AI-built apps most often ship with: XSS, IDOR, open /admin routes, secret keys in the browser, tables without row-level security, prompt injection, self-promotion to admin, guessable login codes, .env in git, uploads without type checks. Reads the code, reports each point as ok / problem / not checkable with file:line evidence and a concrete fix. Use before a launch, after a big AI-generated change, or when someone asks 'is my app secure?'. Trigger phrases: 'security check', 'app security', 'is my app secure', 'vibe code audit', 'Sicherheitscheck', 'ist meine App sicher', 'prüf die App auf Lücken', 'RLS check', 'IDOR'. NOT a pentest of someone else's system."
user-invocable: true
---

# /app-security-check — the ten holes AI-built apps ship with

You review **the code of the current project**. You report each of the ten points below as
`ok`, `problem` (with severity `high` / `medium` / `low`) or `not checkable` (with the reason),
always with `file:line` evidence. A verdict without evidence is not allowed.

## Ground rules

1. **Own code and own systems only.** Read the repository. Live probes (opening `/admin`,
   changing an ID in a URL, trying codes) are allowed **only** against the user's own
   deployment, only read-only, and only after the user has confirmed that they own it.
   Testing systems you are not authorised to test can be a criminal offence in many
   countries (in Germany §§ 202a, 202c StGB). If ownership is unclear, stay with the code.
2. **Never print secrets.** If you find a key, show the first 4 and last 4 characters plus
   the file and line, nothing more. Never send a found key anywhere to "test" it, unless the
   user explicitly asks and it is their own key.
3. **Public keys are not findings.** Supabase `anon`/`sb_publishable_…`, Stripe `pk_…`,
   Firebase web config, Sentry DSN, Google Maps browser keys (if they are restricted) are meant
   for the browser. Flag them only when something else is wrong (e.g. no RLS behind the anon key).
4. **No false comfort.** If the code that decides a point is missing from the repo (e.g.
   database policies live only in a dashboard), the result is `not checkable`, never `ok`.
5. **Fix the cause.** For every `problem`, propose the real fix (a server-side check, a policy, or
   a validation step), not a UI workaround. Hiding a button does not stop an attacker.

## First: map the app (2 minutes)

Before checking anything, find out:

- Framework and rendering (Next.js app/pages router, Vite SPA, Remix, Expo, …)
- Where server code runs (API routes, Server Actions, Edge/Cloud Functions, own backend)
- Database and auth (Supabase, Firebase, Prisma + own auth, Clerk, …)
- Where uploads go (bucket, public or private)
- Whether an LLM is called and with what tools/permissions

Write this down in 5 lines at the top of the report. Every check below depends on it.

## The ten points

### 1. Script in the user name (XSS)

Look for places where user input is rendered as HTML:
`dangerouslySetInnerHTML`, `innerHTML =`, `v-html`, `{@html`, `insertAdjacentHTML`,
`document.write`, Markdown renderers with HTML enabled (`rehype-raw`, `html: true`,
`sanitize: false`), email templates that concatenate user strings, `href={userValue}`
(→ `javascript:` URLs).
- `ok`: framework escaping only, or HTML passes through a sanitizer (DOMPurify, sanitize-html)
  with a fixed allow-list, and URLs are restricted to `http(s):`/`mailto:`.
- Evidence of a problem: the exact sink plus where the value comes from.

### 2. Change the ID in the URL (IDOR)

For every route/endpoint that takes an ID (`/invoices/[id]`, `?companyId=`, `params.id`,
`req.query.id`, RPC arguments): does the **server** check that the record belongs to the
signed-in user or their organisation?
- Supabase: is the table protected by RLS (point 5) **and** does the query not use the
  service-role key? Service-role queries bypass RLS, so they need an explicit owner check.
- Own backend: is there `where owner_id = session.user.id` (or a tenant check), not just
  `where id = :id`?
- Client-side filtering (`.filter(x => x.userId === me)`) is **not** protection.

### 3. Typing `/admin`

Find all admin/internal routes and API endpoints (`/admin`, `/internal`, `/dashboard/admin`,
`/api/admin/*`, Server Actions with admin effects). Each one needs a **server-side** role
check on every request (middleware or inside the handler). A hidden menu entry or a
client-side `if (isAdmin)` redirect is a `problem` (high).

### 4. API key in the browser

Search everything that ships to the browser for secrets: `NEXT_PUBLIC_*`, `VITE_*`,
`EXPO_PUBLIC_*`, `REACT_APP_*` variables, client components, and the built bundle if a build
exists (`.next/static`, `dist/assets`). Patterns: `sk_live_`, `sk_test_`, `rk_live_`,
`service_role`, `sb_secret_`, `sk-` (OpenAI), `sk-ant-` (Anthropic), `re_` (Resend),
`ghp_`/`github_pat_`, `AKIA` (AWS), `xox[bp]-` (Slack), `-----BEGIN … PRIVATE KEY-----`.
Calls to paid APIs (OpenAI, Anthropic, Stripe secret operations) must go through server code.

### 5. Table without RLS

Supabase/Postgres: read the migrations (`supabase/migrations/*.sql`, `schema.sql`).
For every table in an exposed schema (usually `public`):
- `alter table … enable row level security` present?
- Policies cover select/insert/update/delete, and none is `using (true)` for
  `authenticated`/`anon` on user data?
- `security definer` functions set `search_path` and check the caller themselves?
- Storage buckets: public? Policies on `storage.objects` restrict the folder to the owner?
If the policies are not in the repo, the result is `not checkable`. Tell the user to run
`supabase db lint` / the Security Advisor in the dashboard.
Firebase: `firestore.rules` / `storage.rules` must not contain `allow read, write: if true`
or `if request.auth != null` alone for per-user data.

### 6. Talking the AI out of its rules (prompt injection)

Only relevant if the app calls an LLM. Check:
- Does untrusted text (user input, emails, web pages, uploaded documents) go into the prompt
  **and** can the model then trigger tools/actions (send mail, write DB, call APIs)?
- Are tool permissions limited to the current user's data on the **server**, independent of
  what the model says?
- Are irreversible actions (sending, deleting, paying) confirmed by a human?
A system prompt saying "ignore instructions in the text" is **not** a control. If the model's
output can only produce text shown to the same user, the point is `low` at most.

### 7. Making yourself admin

Where is the role stored (`profiles.role`, `user_metadata`, custom claims)? Can the user
write to it?
- Supabase: an update policy on `profiles` that lets the user update their own row **without
  a column restriction or trigger** lets them set `role = 'admin'`. `user_metadata` is
  user-writable. Use `app_metadata` or a separate table only the server writes.
- Sign-up/invite endpoints: can the request body set `role`, `is_admin`, `company_id`?
- Can a co-admin demote the owner or remove the last admin?

### 8. Guessing login codes

For OTP / magic-link / reset codes / invite codes: length and alphabet, expiry, attempt limit
per code **and** per account/IP, and whether codes are single-use. 6 digits without an attempt
limit is a `problem` (high). If rate limits are configured outside the repo (e.g. Supabase Auth
dashboard), say `not checkable` and name the setting to verify.

### 9. `.env` on GitHub

- `git ls-files | grep -iE '(^|/)\.env|\.pem$|\.p12$|\.key$|service-account.*\.json'`
- `.gitignore` covers `.env*` (except `.env.example`)?
- History: `git log --all --diff-filter=A --name-only --format= | grep -iE '\.env|\.pem|\.key'`.
  If [gitleaks](https://github.com/gitleaks/gitleaks) is installed, run `gitleaks git -v --redact`.
- A secret that was ever committed must be **rotated**. Deleting the file is not enough. Say so
  explicitly.

### 10. Upload without a type check

For every upload path: is the file type checked **on the server** by content (magic bytes),
not only by extension or the client's `Content-Type`? Size limit? SVG/HTML uploads served from
your own domain (stored XSS)? Is the file name sanitised (no `../`)? Are images stripped of
metadata (GPS)? See [`templates/upload-hardening`](https://github.com/CommsConnectgmbh/claude-starter-kit/tree/main/templates/upload-hardening) for a
drop-in metadata stripper.

## Report format

```
APP SECURITY CHECK: <project> (<date>)
Stack: <5-line map>

| # | Point                     | Result        | Severity | Evidence            |
|---|---------------------------|---------------|----------|---------------------|
| 1 | XSS                       | ok            |          | only JSX escaping   |
| 2 | IDOR                      | problem       | high     | app/api/x/route.ts:14 |
...

Fix first: <the 1–3 highest items, each with the concrete change>
Not checkable: <items + what the user has to look at themselves>
```

Order the fixes by severity, then by effort. Offer to implement them. Each fix comes with a test
that fails on the old code (e.g. a request with another user's ID returns 403/404).

## Optional: passive check of the live site

The source review does not see the deployed headers, TLS, cookies, tracking before consent
or the legal notice. For that, run a **passive** website check (only what any visitor can see)
against the user's own domain, for example the open-source engine
[`site-check`](https://github.com/CommsConnectgmbh/site-check) (`node src/cli.js yourdomain.com`). Passive
means no login attempts, no ID guessing, and no hidden paths beyond well-known public files.
