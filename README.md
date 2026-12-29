# 🎭 Fake Employee

### One office. One liar. Trust nobody.

![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![WebSockets](https://img.shields.io/badge/WebSockets-Real_Time-black?style=for-the-badge)

**Fake Employee** is a real-time multiplayer social deduction game set in a chaotic office environment. Players must use creativity, deception, observation and teamwork to uncover a hidden imposter before it's too late.

Everyone knows what happened in the office. Except one person.

**Can you figure out who's faking it?**

---

## 🎮 Live Demo

[![Play Now](https://img.shields.io/badge/Play_Now-Fake_Employee-6C3CE0?style=for-the-badge&logo=gamejolt&logoColor=white)](https://fake-employee.vercel.app)

🌐 **Live Website:** https://fake-employee.vercel.app

Play the solo demo with three bots or invite your friends to a private multiplayer room!

> **Note:** The backend is hosted on Render's free tier. The first connection may take up to a minute if the server has been inactive.

---

## 📖 Game Overview

Each round, players receive a secret office scenario, while one player becomes the **Fake Employee** and receives only a broad category.

Players respond with an emoji and a single word, discuss each other's reactions and vote for the suspected imposter.

The Fake Employee must blend in, avoid suspicion and attempt to uncover the actual scenario.

---

## ✨ Key Features

- ⚡ **Real-Time Multiplayer** — Instant game updates powered by WebSockets.
- 🎭 **Secret Roles** — Randomized employee and imposter assignments.
- 🤖 **Solo Mode** — Play independently against three automated opponents.
- 👥 **Private Rooms** — Create and join games using unique room codes.
- 🏆 **Tournament Mode** — Competitive gameplay supporting up to 50 players.
- 🗳️ **Secret Voting** — Private votes with synchronized results.
- ⏱️ **Timed Rounds** — Automatic progression through timed gameplay phases.
- 📊 **Live Leaderboards** — Track individual scores and match standings.
- 🔄 **Session Recovery** — Reconnect to your existing seat after refreshing.
- 📱 **Responsive Design** — Play across desktops, tablets and mobile devices.
- 🎯 **Last-Chance Guess** — Caught imposters get one final opportunity to earn points.

---

## 🕹️ Game Modes

| Mode | Players | Description |
|------|---------|-------------|
| 🤖 Solo Demo | 1 Player + 3 Bots | Explore the game independently |
| 👥 Team Room | 4–10 Players | Private multiplayer matches |
| 🏆 Office Tournament | 8–50 Players | Qualifying rounds followed by a competitive final |

---

## 🎯 How to Play

1. 🚪 **Create or Join a Room** — Enter your nickname and invite other players using the room code.
2. 🎭 **Discover Your Role** — Receive your secret scenario or imposter category.
3. 😎 **React** — Submit one emoji and one word.
4. 💬 **Discuss** — Analyze everyone's reactions through spoken discussion and identify suspicious players.
5. 🗳️ **Vote** — Secretly select the player you believe is the imposter.
6. 🔍 **Reveal** — Discover the real Fake Employee.
7. 🏆 **Earn Points** — Compete across multiple rounds to become the champion.

### ⏳ Round Timeline

| Phase | Duration |
|-------|----------|
| Role Reveal | 5 seconds |
| Reaction | 20 seconds |
| Discussion | 45 seconds |
| Voting | 15 seconds |
| Imposter Guess (if caught) | 10 seconds |

### 🏅 Scoring System

| Action | Points |
|--------|--------|
| Employee correctly identifies the imposter | +100 |
| Imposter successfully escapes detection | +300 |
| Caught imposter correctly guesses the scenario | +150 |

---

## 🛠️ Tech Stack

### Frontend

| Technology | Purpose |
|------------|---------|
| React.js | Component-based user interface |
| Vite | Development server and build system |
| Tailwind CSS | Responsive styling and UI design |
| JavaScript | Client-side interactions |
| WebSocket API | Real-time server communication |

### Backend

| Technology | Purpose |
|------------|---------|
| Python | Server-side programming |
| FastAPI | Backend API and WebSocket endpoints |
| Uvicorn | ASGI server |
| Asyncio | Asynchronous operations and game timers |
| JSON | Office scenario storage |
| In-Memory State | Active rooms, players and match data |

### Deployment & Development

| Technology | Purpose |
|------------|---------|
| Git | Version control |
| GitHub | Source code management |
| GitHub Actions | Automated testing and build checks |
| Vercel | Frontend deployment |
| Render | Backend deployment |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Players] --> B[React Frontend - Vercel]
    B <-->|Secure WebSockets| C[FastAPI Backend - Render]
    C --> D[Game Engine]
    D --> E[Room Management]
    D --> F[Scenario Management]
    D --> G[Voting and Scoring]
    D --> H[Tournament Management]
```

The backend maintains the authoritative game state, manages player roles, validates actions, calculates scores and synchronizes gameplay across all connected clients.

---

## 📂 Project Structure

```text
fake-employee/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── Round.jsx
│   │   ├── useRoom.js
│   │   └── index.css
│   ├── package.json
│   └── vercel.json
│
├── backend/
│   ├── main.py
│   ├── game.py
│   ├── lobby.py
│   ├── match.py
│   ├── bots.py
│   ├── tournament.py
│   ├── scenarios.json
│   ├── requirements.txt
│   └── tests/
│
├── docs/
├── .github/workflows/
├── render.yaml
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.12
- Node.js 24
- npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/GitSamarth/fake-employee.git
cd fake-employee
```

### 2. Set Up the Backend

Open a terminal and run the following commands.

**Windows (PowerShell)**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --workers 1
```

**macOS / Linux**

```bash
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn main:app --workers 1
```

The backend will run at `http://localhost:8000`.

### 3. Set Up the Frontend

Open another terminal from the project root.

```bash
cd frontend
npm ci
npm run dev
```

### 4. Launch the Game

Open your browser and visit `http://localhost:5173`.

---

## 🌐 Deployment

![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

| Service | Platform | URL |
|---------|----------|-----|
| Frontend | Vercel | [Live Game](https://fake-employee.vercel.app) |
| Backend | Render | [Backend API](https://fake-employee-api.onrender.com) |
| Health Check | Render | [API Status](https://fake-employee-api.onrender.com/health) |
| Source Code | GitHub | [Repository](https://github.com/GitSamarth/fake-employee) |

### Environment Variables

**Frontend**

```env
VITE_API_URL=https://fake-employee-api.onrender.com
```

**Backend**

```env
FRONTEND_ORIGINS=https://fake-employee.vercel.app
```

For detailed instructions, refer to the [Deployment Guide](docs/deploy.md).

---

## 🔮 Future Enhancements

- 💬 In-game text and voice chat.
- 🎨 Customizable player avatars.
- 📝 User-generated office scenarios.
- 📈 Persistent player statistics and match history.
- 🏆 Global leaderboards.
- 🌍 Public matchmaking.
- 💾 Persistent game state and recovery.

---

## 👨‍💻 Developer

**Samarth Mahajan**

[![GitHub](https://img.shields.io/badge/GitHub-GitSamarth-181717?style=for-the-badge&logo=github)](https://github.com/GitSamarth)

---

<div align="center">

⭐ If you enjoyed this project, consider giving it a star!

**Think fast. Bluff smart. Trust nobody.** 🎭

</div>