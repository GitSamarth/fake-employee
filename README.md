# Fake Employee

**One office. One liar. Trust nobody.**

A team gets the same office mishap, except for one imposter who only knows the category. Everyone reacts with one emoji and one word. Can you spot the bluff before the imposter works out what happened?

Built by Samarth Mahajan for the Sowaka internship assignment.

## Try it

Choose **Try solo demo · 3 bots** to play alone. Submit a clue, compare reactions and choose **Skip to voting**. Tap a name to lock your vote. After the reveal, tap **Next round**.

| Mode | Players | Format |
| --- | --- | --- |
| Solo demo | 1 + 3 bots | Five rounds with optional discussion skip |
| Team room | 4–10 | Five rounds by default, or one imposter turn each |
| Office tournament | 8–50 | Balanced qualifiers, top two per room, one final starting at zero |

For team play, one person creates a room and shares the five-character code. Join from separate phones and discuss in person or on a call. A short clue gives everyone a turn, and nobody sits out after a vote.

## How a round works

Read your role (5s), react (20s), discuss (45s) and vote privately (15s). The imposter is caught only with a unique lead. If caught, they have 10 seconds to identify the situation. A tied vote or no votes means escape. The reveal stays open until the host continues.

Correct employee voters earn **100** each, even on an escape. The imposter earns **300** for escaping or **150** for a correct last-chance guess. Tied match leaders share the win.

## Run locally

Use Python 3.12 and Node.js 24. Open two terminals at the repository root.

**Backend · Windows PowerShell**

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --workers 1
```

**Frontend**

```sh
cd frontend
npm ci
npm run dev
```

Open [localhost:5173](http://localhost:5173). Check [backend health](http://127.0.0.1:8000/health) if a room fails to open. See the [player and setup guide](docs/guide.md) for phone access, macOS/Linux and automated tests.

## Design and deployment

React renders the latest server state. FastAPI validates actions and uses an asyncio timer per active room. Each phone receives a private view over a native WebSocket. A saved seat token restores the same session on refresh. Vite and Tailwind handle the interface.

Deploy the repository's [Render Blueprint](render.yaml) with one Python worker. Import [frontend](frontend) into Vercel with the Render URL in `VITE_API_URL`. Allow the exact production origin in `FRONTEND_ORIGINS` on Render. Follow the [deployment checklist](docs/deploy.md) and [code walkthrough](docs/walkthrough.md).

## Limits and future work

Rooms live in one process. A restart clears ongoing matches. The game uses spoken discussion, and bots vote and guess randomly. Tournament rosters are fixed after splitting. The server keeps the deck out of the browser bundle, but anyone with source access can read the scenarios. Future work includes extra qualifying stages, replacement seats and durable match recovery.
