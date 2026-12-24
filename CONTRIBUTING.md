# Contributing to System Design Quest

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Setup Development Environment

### Prerequisites
- Docker & Docker Compose (for database and services)
- Node.js 22 (for frontend; the version CI uses)
- Python 3.9+ (for backend; CI tests 3.9)
- Git

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/Gervic/system-design-quest.git
   cd system-design-quest
   ```

2. **Start services with Docker Compose**
   ```bash
   docker compose up -d postgres
   cp .env.example apps/api/.env
   ```

3. **Backend Setup**
   ```bash
   cd apps/api
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python -m app.core.init_db   # migrations + seed
   python -m uvicorn app.main:app --reload
   ```

4. **Frontend Setup**
   ```bash
   cd apps/web
   npm install
   npm run dev
   ```

## Project Structure

- `apps/web/` - Next.js frontend
- `apps/api/` - FastAPI backend
- `packages/contracts/` - Shared schemas
- `content/` - Curriculum and educational content
- `infrastructure/` - Docker and deployment configs

## Development Workflow

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make changes and commit: `git commit -am "Add my feature"`
3. Run tests: `npm test` (frontend) or `pytest` (backend)
4. Push to your fork: `git push origin feature/my-feature`
5. Open a Pull Request

## Code Standards

### Frontend (TypeScript/React)
- Use TypeScript for all files
- Follow Tailwind CSS conventions
- Format with Prettier
- Lint with ESLint

### Backend (Python)
- Format with Black
- Lint with Ruff
- Follow PEP 8 conventions
- Add type hints

## Testing

```bash
# Frontend
cd apps/web
npm run test         # Unit tests
npm run test:e2e     # E2E tests

# Backend
cd apps/api
pytest              # Run all tests
pytest -v           # Verbose output
pytest --cov        # With coverage
```

## Pull Request Process

1. Update documentation if needed
2. Add tests for new features
3. Ensure tests pass
4. Provide a clear PR description
5. Link related issues

## Questions?

Open an issue on GitHub or start a discussion. We're here to help!

---

**Learn by understanding. Master by building.** 🚀
