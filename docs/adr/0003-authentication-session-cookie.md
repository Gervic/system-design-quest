# ADR 0003 — Authentication: backend-issued JWT, held in an httpOnly cookie by the Next.js server

Status: accepted

## Context
`CLAUDE.md` (3.1) lists Supabase as a candidate for authentication and asks to "validate the final auth boundary
before implementation". The product is a portfolio project with one backend (FastAPI) and one web app. Requirements:
identity must come from a verified server-side context (8.3), the browser must not hold privileged credentials (5.1),
and cookies, when used, must be secure and HTTP-only (10).

## Decision
- **The FastAPI backend owns identity.** `POST /auth/register` and `POST /auth/login` use bcrypt password hashes
  (passlib) and issue a signed JWT (HS256, `SECRET_KEY`, subject = user id, 30 minutes,
  `ACCESS_TOKEN_EXPIRE_MINUTES`). Every private route resolves the user with `get_current_user`, which also rejects
  inactive users. The API refuses to start in production with the default `SECRET_KEY`.
- **The browser never sees the token.** The Next.js server (route handlers under `app/api/*`) calls the backend,
  then stores the token in the `sdq_token` cookie: `httpOnly`, `SameSite=Lax`, `Secure` in production, `Max-Age`
  equal to the token lifetime. All later calls go through those handlers, which attach the token as a bearer header
  server-side and forward only whitelisted fields. Server components use the same cookie.
- **Handlers return stable error codes** (`invalid_credentials`, `unavailable`, ...), never backend text. Login gives
  the same answer for an unknown e-mail and a wrong password, and verifies a dummy hash for unknown users so timing
  does not reveal which e-mails exist.
- **Authorization is enforced in the backend** for every object (ownership checks return 404 for other users'
  data). Admin is a column (`users.is_admin`) changed only with `scripts/make_admin.py`; `/auth/me` exposes it only as
  a display hint.
- Supabase (or another managed identity provider) is **not** used. Auth is isolated behind `get_current_user` and
  the Next.js `lib/auth` module, so replacing it later means changing those two places.

## Alternatives considered
- **Supabase Auth:** less code for sessions, password reset and social login, but adds a second source of identity
  and a service to run, and it needs the backend to validate foreign tokens. Not justified for the current goal.
- **Token in `localStorage` / sent straight from the browser to FastAPI:** simpler, but any XSS would exfiltrate it,
  and it would require CORS with credentials on the API.
- **Server-side session store (opaque session id):** allows instant revocation, but needs shared state. Deferred.

## Consequences
- The cookie is `SameSite=Lax` and the handlers only act on JSON bodies, which together stand in for CSRF tokens.
  If a form-encoded or cross-site flow is ever added, revisit this.
- **Revocation:** each user has a `token_version` (migration 0007). Tokens carry it in the `tv` claim and
  `get_current_user` rejects a token whose version differs, so `POST /auth/logout` (which increments the version)
  makes every token issued so far stop working at once, on all devices; the Next.js logout handler calls it before
  clearing the cookie (the cookie is cleared even if the call fails). Costs: logout is "sign out everywhere" (there is
  no per-device session), and a token without the claim counts as version 0. Logging in again does not bump the
  version, so sessions on other devices survive a new login.
- **Sliding session renewal (no refresh token).** The access token still lives 30 minutes, but an *active* session is
  renewed: `POST /auth/refresh` takes a still-valid token and returns a new one with a fresh lifetime, the same
  `token_version` and the same login time (`at` claim). It refuses (`401 {"code": "session_expired"}`) once
  `SESSION_MAX_AGE_HOURS` (default 168 = 7 days) have passed since the original login, never renews an expired or
  revoked token, and is rate limited per user. The Next.js middleware calls it for page and API requests when less
  than 15 minutes of the token are left, and rewrites the cookie (a refusal clears the cookie; a temporary failure
  keeps the current token). The middleware only reads `exp` from the unverified payload to decide *when to ask*; the
  backend decides everything. So someone who keeps using the app stays signed in for up to 7 days, and someone idle for
  30 minutes signs in again. Why not a refresh token: a long-lived credential needs a server-side session store (and
  rotation and reuse detection) to be safer than this, and the portfolio scope does not justify it. Costs: a stolen
  token that its thief keeps using can be renewed until the 7-day limit, a logout or a password reset (all end it);
  there are no per-device sessions; and parallel requests inside the window each renew (harmless, but extra calls).
- **Rate limiting on `/auth/*`** (`app/core/rate_limit.py`, in-memory sliding window, answer `429` with
  `{"code": "rate_limited"}` and `Retry-After`): login allows 5 failed attempts per e-mail and 30 attempts per address
  in 15 minutes (a success clears the e-mail's failures), and registration allows 10 per address per 15 minutes
  (`AUTH_*` settings). Unknown e-mails count like real ones, and the check runs before the password is verified.
  Limits: the state lives in one process (a restart or several workers weaken it; a shared store is the upgrade
  path), and anyone can lock a known e-mail out of login for 15 minutes by failing on purpose. Behind the Next.js
  server the backend sees only that server's address, so the handlers forward the visitor's `X-Forwarded-For` and the
  API uses it only with `AUTH_TRUST_PROXY_HEADERS=true`; enable that only when the API is not reachable directly,
  otherwise the header can be spoofed. Without it, all visitors share one address bucket.
- **Registration does not reveal registered e-mails:** `POST /auth/register` answers `202 {"status": "accepted"}`
  whether the account was created or the e-mail already existed (an existing address changes nothing, and the same
  password hashing runs so timing matches). The Next.js handler signs the visitor in right after; that only works
  for the real owner, and a failure answers with the generic `sign_in_instead` message ("we couldn't create an
  account with these details; if you already have one, log in"). The cost is usability: someone who forgot they
  have an account gets a vague message. A taken **username** is still reported (409) when the e-mail is new, so
  usernames can be probed (they are not shown anywhere else), though only within the registration rate limit.
- **E-mail verification and password reset** (migration 0008: `users.email_verified_at`, `auth_tokens`). Tokens are
  256-bit random values, single use, expiring (verification 24 h, reset 30 min) and stored only as a SHA-256 hash; a
  new request replaces the earlier unused one. Registration mails a verification link; `POST /auth/verify-email`
  confirms it (the token is the credential, no session needed; the web page confirms with a POST on load so link
  scanners cannot burn the token). Unverified users can still log in and learn: verification is shown as a dashboard
  banner (with a rate-limited resend), not a gate. `POST /auth/forgot-password` answers `202` for any address and
  sends the mail from a background task, so neither the answer nor its timing depends on whether the account exists
  (the database lookup itself is not equalised; the per-address and per-visitor limits bound probing).
  `POST /auth/reset-password` sets the password, bumps `token_version` (every session ends), marks the address
  verified (the link reached the mailbox) and clears the login lock-out. Signing up with an address that already
  exists mails its owner a notice (at most one per window) pointing to the reset page, which removes the vagueness of
  the generic sign-up message. E-mail goes through an adapter (`app/core/email_sender.py`): `smtp` (required in
  production, `EMAIL_PROVIDER` is refused otherwise), `console`, `file` (end-to-end tests) and `fake` (unit tests);
  delivery failures are logged without the body and never change the HTTP answer. The reset and verification pages
  send `Referrer-Policy: no-referrer` because the token is in the URL. Limits: no mail delivery was exercised against
  a real SMTP server (only a faked `smtplib`), and mail-bombing a victim is bounded only by the in-memory limits above.
- The Next.js middleware only handles locales; it does not check sessions. Pages that need the user (the dashboard
  and the admin area) check the cookie on the server and redirect to the login. The data itself is protected by the
  backend, which answers 401 to every private request without a valid token.
