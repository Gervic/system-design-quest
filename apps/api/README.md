# System Design Quest - Backend API

FastAPI-based backend for the System Design Quest learning application.

## Project Structure

```
app/
├── api/              # API endpoints and routers
├── core/             # Configuration, constants, security
├── modules/          # Business logic modules
│   ├── learning/     # Learning content and lessons
│   ├── missions/     # Mission management
│   ├── gamification/ # XP, achievements, progression
│   ├── architecture/ # Architecture building and storage
│   ├── simulation/   # Simulation engine
│   └── ai/           # AI services (Anthropic, Mentor)
└── database/         # Database setup and ORM
```

## Setup

1. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or `venv\Scripts\activate` on Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp ../../.env.example .env
   ```

4. Run migrations (the schema is managed only by Alembic):
   ```bash
   alembic upgrade head
   ```

   Optionally seed the initial track, missions and achievements. This also applies
   pending migrations, and is safe to run more than once:
   ```bash
   python -m app.core.init_db
   ```

5. Start the server:
   ```bash
   python -m uvicorn app.main:app --reload
   ```

API will be available at http://localhost:8000
API docs at http://localhost:8000/docs

## Development

### Running tests
```bash
pytest
```

### Code formatting
```bash
black .
```

### Linting
```bash
ruff check .
```
