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
- There is **no refresh token and no revocation**: a session ends after 30 minutes and the learner signs in again;
  logout only clears the cookie, and a stolen token stays valid until it expires. Acceptable for now; a refresh or
  session-store design would need a new ADR.
- **Rate limiting on `/auth/*`** (`app/core/rate_limit.py`, in-memory sliding window, answer `429` with
  `{"code": "rate_limited"}` and `Retry-After`): login allows 5 failed attempts per e-mail and 30 attempts per address
  in 15 minutes (a success clears the e-mail's failures), and registration allows 10 per address per 15 minutes
  (`AUTH_*` settings). Unknown e-mails count like real ones, and the check runs before the password is verified.
  Limits: the state lives in one process (a restart or several workers weaken it; a shared store is the upgrade
  path), and anyone can lock a known e-mail out of login for 15 minutes by failing on purpose. Behind the Next.js
  server the backend sees only that server's address, so the handlers forward the visitor's `X-Forwarded-For` and the
  API uses it only with `AUTH_TRUST_PROXY_HEADERS=true`; enable that only when the API is not reachable directly,
  otherwise the header can be spoofed. Without it, all visitors share one address bucket.
- Registration answers 409 for an e-mail that already exists, which lets someone check whether an address is
  registered. It was kept for usability; it should be revisited together with rate limiting.
- There is no e-mail verification and no password reset.
- The Next.js middleware only handles locales; it does not check sessions. Pages that need the user (the dashboard
  and the admin area) check the cookie on the server and redirect to the login. The data itself is protected by the
  backend, which answers 401 to every private request without a valid token.
