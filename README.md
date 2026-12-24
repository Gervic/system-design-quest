# System Design Quest

A gamified web application to learn System Design through interactive missions, visual architecture building, and simulation.

## 🎯 Vision

Learn System Design by building systems. This application teaches foundational concepts of distributed systems, scalability, and architectural patterns through hands-on experience—not just theory.

**Core Principle:** Understanding becomes concrete when you visualize, build, experiment, and justify your decisions.

## 🏗️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | Next.js + TypeScript + Tailwind CSS |
| **Architecture Builder** | React Flow (`@xyflow/react`) |
| **Backend** | Python + FastAPI |
| **Database** | PostgreSQL |
| **Content Generation** | Anthropic Claude API |
| **Internationalization** | next-intl (português + English) |
| **Validation** | Pydantic + JSON Schema |
| **Testing** | Pytest, Vitest, Playwright |
| **CI/CD** | GitHub Actions |
| **Local Dev** | Docker Compose |

## 📚 Project Structure

```
system-design-quest/
├── apps/
│   ├── web/                 # Next.js frontend (App Router, next-intl, React Flow)
│   │   └── e2e/             # Playwright end-to-end tests
│   └── api/                 # FastAPI backend (modular monolith) + Alembic migrations
├── packages/
│   └── contracts/           # Generated JSON Schema of the architecture graph
├── docs/adr/                # Architecture decision records
├── content/                 # Curriculum folders (reserved; lessons are seeded from apps/api)
├── infrastructure/
└── Plan.md                  # Full PRD v1.1
```

Backend modules (`apps/api/app/modules`): `learning`, `missions`, `gamification`, `architecture`,
`simulation` and `ai` (AI Mentor and content generation). See [CLAUDE.md](./CLAUDE.md) for the
engineering rules and module boundaries.

## 🎮 What works today (MVP)

- **Accounts** — register / log in; the language (`en`, `pt-BR`) is an explicit preference. The session
  is an `httpOnly` cookie set by the Next.js server; the browser never sees the API token. Logout revokes the token,
  an active session is renewed for up to 7 days, e-mail addresses are confirmed through a mailed link, and a forgotten password is reset through one (rate limited,
  and the answers never reveal whether an address has an account).
- **Learning Engine** — localized lessons with server-graded quizzes.
- **Gamification** — XP granted only by the backend, once per event (retry-safe), career levels and achievements.
- **Missions** — all five Tech Foundations missions are playable, in order: each one unlocks when the previous one is
  completed. Each needs its lessons and a design that meets
  the mission's requirements; missions 2 to 5 also need a healthy simulation of the mission's scenario.
  1. “How the Internet Works”: three lessons, then draw the route of a request (client → internet → DNS → server).
     It has no simulation step.
  2. “Build Your First App”: client, server and database.
  3. “Handle the Traffic”: scale out with a load balancer in front of at least two servers.
  4. “Make It Faster”: find the database bottleneck and put a cache in front of it.
  5. “Never Go Down”: keep the app running when a server fails, which needs spare capacity in the remaining servers.
- **Architecture Builder** — React Flow canvas over a versioned, library-independent graph contract, with
  backend validation, versioned saves and a text alternative to the diagram.
- **Simulation Engine** — deterministic, LLM-free steady-state model with seven scenarios (normal traffic,
  growing traffic, popular pages, traffic spike, server failure, peak traffic with a server down, database failure), bottleneck analysis and run comparison.
- **AI Mentor** — Socratic hints grounded in the learner's own validation and simulation results. It never
  grades, grants XP or unlocks missions. The default provider is rule based (no external service).
- **Content generation** — admin-only workflow: Claude drafts a lesson, a deterministic validator checks it,
  an editor approves and publishes. Nothing is published automatically.

### Known limitations

- Failover is modelled only at the load balancer: the simulator does not yet route around a failed load balancer or
  database (no replicas), so those stay single points of failure.
- The simulator counts requests, not time: it finds bottlenecks but does not measure latency (the lessons say so).
- The Anthropic content adapter was verified once against the real API (`claude-haiku-5-5`, one lesson). Other
  models and topics need your own `ANTHROPIC_API_KEY`, and every draft must be reviewed by hand before publishing.
- Account e-mails are only exercised with fakes and files; sending through a real SMTP server is untested.
- The simulator is an educational model, not a benchmark. Its assumptions are listed with every result.
- The mentor's conversation is not restored after a page reload (it is kept on the server).
- Tested on Python 3.9 and Node 22 (CI). Other versions are untested.

## 🚀 Getting Started

**Prerequisites:** Docker, Python 3.9+, Node.js 22 (see the note above), Git.

1. **Clone and start PostgreSQL**
   ```bash
   git clone https://github.com/Gervic/system-design-quest.git
   cd system-design-quest
   docker compose up -d postgres
   ```

2. **Configure the backend.** The API reads `apps/api/.env`; the example works as is for local development.
   ```bash
   cp .env.example apps/api/.env
   ```
   Set a real `SECRET_KEY` outside local development (the API refuses the default in production).
   `ANTHROPIC_API_KEY` is only needed for content generation.

3. **Backend** — create the schema with Alembic and seed the first track, lessons, missions and achievements
   (safe to repeat):
   ```bash
   cd apps/api
   python -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python -m app.core.init_db
   python -m uvicorn app.main:app --reload
   ```

4. **Frontend** (in another terminal). The Next.js server reaches the API through `API_URL`
   (default `http://localhost:8000`).
   ```bash
   cd apps/web
   npm install && npm run dev
   ```

   Account e-mails (confirmation, password reset) are printed in the API log by default (`EMAIL_PROVIDER=console`), so
   in development copy the link from there. Set `EMAIL_PROVIDER=smtp` and the `SMTP_*` variables to send real mail.

5. **Open**
   - App: http://localhost:3000/en (or `/pt-BR`)
   - API docs: http://localhost:8000/docs

### Editor / admin role

The content workflow lives at `/en/admin/content` and is restricted to admins. The role can only be granted
from the command line, never through the API. Register a user first, then:

```bash
cd apps/api && python scripts/make_admin.py you@example.com          # add --revoke to remove it
```

## 🧪 Tests and checks

| What | Command (directory) |
|------|---------------------|
| Backend unit and API tests | `pytest` (`apps/api`) — SQLite in memory, fake AI providers, no network |
| Frontend types / lint | `npm run type-check` and `npm run lint` (`apps/web`) |
| Frontend unit and component tests | `npm test` (`apps/web`) |
| Production build | `npm run build` (`apps/web`) |
| End-to-end journey | `npm run test:e2e` (`apps/web`) |

The end-to-end suite starts its own API (a fresh SQLite database, migrated and seeded) and the production
build of the web app on ports 8100 and 3100, so it does not touch your development database. Set
`E2E_PYTHON` to the Python that has the API requirements installed (for example `apps/api/venv/bin/python`).
The first run needs the browser: `npx playwright install chromium`.

If you change the architecture graph models, regenerate the contract with
`python scripts/export_architecture_schema.py` in `apps/api` (a test fails when it is stale). If you change any API response model, also run `python scripts/export_openapi.py` (a test fails when the OpenAPI
document is stale). Then run `npm run generate:types` in `apps/web` to refresh the TypeScript types
(`npm run check:types` fails in CI when they are stale). Database changes
need an Alembic migration (`alembic revision --autogenerate -m "..."`); a test fails when models and migrations drift.

**CI** (GitHub Actions) runs on every push to `main` and every pull request: backend tests, migrations on
PostgreSQL 16 (upgrade, drift check, downgrade), frontend checks and the end-to-end journey.

## 📖 Documentation

- **[Plan.md](./Plan.md)** — complete PRD with requirements and roadmap
- **[CLAUDE.md](./CLAUDE.md)** — engineering guidelines and module boundaries
- **[docs/adr](./docs/adr)** — architecture decisions: AI Mentor, AI content workflow, authentication, architecture graph contract, simulation model
- **[CONTRIBUTING.md](./CONTRIBUTING.md)** — how to contribute

## 🤝 Contributing

This is a portfolio/learning project. Contributions welcome!

---

**Learn by understanding. Master by building.** 🚀
