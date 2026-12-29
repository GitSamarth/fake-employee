# Publish Fake Employee

Deploy the backend first. Use one GitHub repository for both services. The frontend connects directly to Render over secure WebSockets.

## 1. GitHub

If starting from the ZIP, extract it and open the folder containing README.md and render.yaml. With Git and GitHub CLI installed, sign in and run the following for a new repository. The public option makes all source files, including the scenario deck, visible. Choose private instead if required and grant the reviewers access.

```powershell
gh auth login
git init -b main
git add .
git status --short
git commit -m "Build Fake Employee multiplayer game"
gh repo create fake-employee --public --source=. --remote=origin --push
gh repo view --web
```

Check the staged file list before committing. Keep credentials and local environment files out of Git. If you already have a remote, push to that repository instead of creating a second one. The checks workflow starts FastAPI, runs the Python tests, and builds React on pushes and pull requests.

## 2. Render

1. Open the [Render dashboard](https://dashboard.render.com/). Choose **New → Blueprint** and connect the repository. Review the free web service in the root `render.yaml`.
2. If you already know your Vercel production origin, enter it for `FRONTEND_ORIGINS`. Otherwise use `http://localhost:5173` temporarily. The production site will remain blocked until step 4.
3. Deploy. Copy the assigned HTTPS origin with no trailing slash. Open its `/health` endpoint and check for `{"ok":true}`.

For manual setup, choose a Python web service rooted at `backend`, build with `python -m pip install -r requirements.txt` and start with `python -m uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1`. Keep one instance because each process has its own rooms.

## 3. Vercel

1. In [Vercel](https://vercel.com/new), import the same GitHub repository. Set **Root Directory** to `frontend`. Select Vite. The included vercel.json uses npm ci, npm run build and dist.
2. Add `VITE_API_URL` in Production. Paste the HTTPS origin from step 2, without /health or /ws. The client derives `wss://<render-host>/ws`. Only set `VITE_WS_URL` if overriding the socket endpoint. Vite exposes these values to browsers, so never put credentials in them.
3. Deploy and copy the stable production URL. Redeploy after changing any Vite environment variable.

## 4. Connect and verify

Set Render's `FRONTEND_ORIGINS` to the exact Vercel production origin, including https and no path or trailing slash. Save and wait for Render to restart. Multiple origins must be comma-separated. The same list controls HTTP CORS and the WebSocket Origin check. Allow preview URLs individually only when needed.

- Open the Vercel link in a signed-out browser. The home screen alone does not verify the server connection.
- Start the solo demo and submit a clue. Check the vote confirmation and host-controlled reveal.
- Create a casual room and join from a second device. Refresh the guest tab and check that it keeps its seat.
- Add the verified game link near the top of README.md and set it as the GitHub repository website. Submit the Vercel production link and GitHub repository URL.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| HTTP 404 at the Render root | Open /health. The game itself is hosted on Vercel. |
| WebSocket handshake returns 403 | Compare the browser origin with FRONTEND_ORIGINS. |
| Socket points to vercel.app | Check VITE_API_URL, remove any incorrect override and redeploy Vercel. |
| First connection is slow | The free service may be waking up. Wait for /health and try again. |
| Local ECONNREFUSED | Start FastAPI on 127.0.0.1 port 8000 and keep its terminal open. |

Avoid deployments during play. A backend restart drops in-memory rooms. The included configuration does not provision a database or a paid service.

[Render Blueprint reference](https://render.com/docs/blueprint-spec) · [Render WebSockets](https://render.com/docs/websocket) · [Render free service limits](https://render.com/docs/free) · [Vercel environment variables](https://vercel.com/docs/environment-variables)
