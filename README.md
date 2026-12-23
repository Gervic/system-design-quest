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
│   ├── web/                 # Next.js frontend
│   ├── api/                 # FastAPI backend
├── packages/
│   └── contracts/           # Shared JSON schemas
├── content/
├── infrastructure/
└── Plan.md                  # Full PRD v1.1
```

## 🎮 Key Features (MVP Scope)

- **Learning Engine** — Multilingual lessons with interactive quizzes
- **Gamification** — XP-based progression through career path missions
- **Architecture Builder** — Visual canvas with drag-and-drop components
- **Simulation Engine** — Test designs against traffic scenarios
- **AI Mentor** — Socratic questioning for reflection
- **Content Generation** — Powered by Anthropic Claude API

## 📋 MVP Success Criteria

- [ ] User signup and language selection
- [ ] Complete at least one lesson
- [ ] XP and progress registration
- [ ] Build architecture with visual components
- [ ] Simulator runs 3+ scenarios and identifies bottlenecks
- [ ] AI Mentor questions decisions contextually
- [ ] Content generation via Anthropic works
- [ ] Portuguese + English support
- [ ] Automated tests cover main flows

## 🚀 Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/Gervic/system-design-quest.git
   cd system-design-quest
   ```

2. **Set up environment**
   ```bash
   docker-compose up -d
   ```

3. **Backend** (Python + FastAPI)
   ```bash
   cd apps/api
   python -m venv venv && source venv/bin/activate
   pip install -r requirements.txt && python -m uvicorn app.main:app --reload
   ```

4. **Frontend** (Next.js)
   ```bash
   cd apps/web
   npm install && npm run dev
   ```

5. **Access**
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

## 📖 Documentation

- **[Plan.md](./Plan.md)** — Complete PRD with requirements and architecture
- Full documentation coming soon

## 🤝 Contributing

This is a portfolio/learning project. Contributions welcome!

---

**Learn by understanding. Master by building.** 🚀
