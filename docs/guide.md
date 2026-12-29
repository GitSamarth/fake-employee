# Fake Employee

A quick office bluffing game. One player misses the office mishap and has to improvise. Everyone participates from their own browser. A single emoji and word give everyone a way to participate, and nobody is eliminated. A five-round game fits a short team break.

## Try it solo

Choose **Try solo demo · 3 bots** on the home screen. No nickname or room code is needed. Submit a reaction, inspect the bot clues, then use **Skip to voting** to shorten the discussion. The three labeled bots use card associations as employees and generic bluffs as imposters. They vote randomly and guess randomly when caught. They do not simulate spoken discussion. Exit demo returns to the home screen.

## Run on Windows

Install Python 3.12 and Node.js 22.12+ or 24. Open two PowerShell terminals in the extracted fake-employee directory. Run ipconfig and find your Wi-Fi adapter's IPv4 address. Replace 192.168.1.23 in the first terminal with that address.

**Terminal 1**

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:FRONTEND_ORIGINS="http://192.168.1.23:5173,http://127.0.0.1:5173,http://localhost:5173"
.\.venv\Scripts\python.exe -m uvicorn main:app --workers 1
```

**Terminal 2**

```powershell
cd frontend
npm ci
.\node_modules\.bin\vite.cmd --host 0.0.0.0
```

On the same trusted Wi-Fi, open http://192.168.1.23:5173 on each phone. Allow Node on private networks if prompted. Guest Wi-Fi can isolate devices. Use a private network where devices can reach each other. Stop the servers with Ctrl+C after testing.

## Run on macOS or Linux

Use two terminals from the project root. For local testing the default loopback origins are sufficient.

```sh
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn main:app --workers 1
```

```sh
cd frontend
npm ci
npm run dev
```

For phones, export `FRONTEND_ORIGINS` using the same values as in the Windows example with your laptop's LAN address. Start Vite with `npm run dev -- --host 0.0.0.0`.

## Check the lobby

1. Create a room. Join with the five-character code from another phone. Try a duplicate nickname and then a unique one.
2. Reach four players. Extra independent tabs opened from the original URL can fill seats. Expect Team ready. The eleventh player should be rejected.
3. Refresh a guest tab. The same seat should return. Tap Leave room on the host phone. The next connected player should become host.
4. Disconnect a guest. After the server detects the disconnect, the seat is reserved for 60 seconds. Reconnect in the same tab within that window.

## Play a match

Five rounds are the default. The server draws without replacement and shuffles the role queue. With four players, all four take a turn before the fifth round, and the same person cannot be imposter twice in a row. With more than five players, select **One turn each** for a longer match that gives every player a turn.

At four connected players the host can select **Start game**. Only connected seats enter. New players must wait for the host to reopen the lobby. Keep screens private.

1. Read the private role for 5 seconds. Employees get the situation. The imposter gets the broad category.
2. Pick an emoji and one word of up to 20 letters in 20 seconds. Missed submissions become “No reaction”.
3. Discuss the clues out loud for 45 seconds. Avoid saying exactly what happened.
4. Tap another player to lock a secret vote in 15 seconds. A green highlight confirms your selection and “Vote locked” appears on your phone. The last voter sees their confirmation on the next screen. Everyone else sees only totals at reveal. Missed votes abstain. Reactions and votes end early when everyone submits.
5. Only an imposter with a unique lead in votes is caught. They get 10 seconds to choose from four situations. A tie or no votes means escape.
6. The reveal stays open until the host continues. Correct employee voters earn 100 even on escape. An escape earns 300. A caught imposter earns 150 for a correct guess and zero otherwise. Tied leaders share the win.

Only the host can tap **Next round**, or **Show standings** after the last round. In the solo demo you are the host. The scoreboard shows points earned that round and the running total. The host can choose **Play again** to start at zero or **Back to lobby** to change players.

If fewer than four remain online after a casual reveal, the host may end the match or wait for four to return and press Next round. Players who reconnect after missing a round start wait for the next round. Refresh in the same tab to recover during a round. Leave room forfeits the seat. The original roster stays on the scorecard and missing actions time out.

## Office tournament

1. The organizer selects **Tournament**, enters a nickname and shares one office code. Everyone else chooses **Join room**. Include the organizer in the 8–50 players.
2. When everyone is online, the organizer taps **Split into rooms**. The server balances players across 2–5 qualifiers of 4–10. Each room gets its own host. Sit separately or use separate calls.
3. Each host selects **Start qualifier** and controls each subsequent round. Everyone gets one imposter turn. The office shares a shuffled deck. The server prefers unused cards, reshuffles when needed, and avoids simultaneous cards and repeats within a match.
4. Each host taps **Show standings**. The top two advance by points, then correct employee votes, then correct imposter guesses. A disclosed random draw settles any remaining cutoff tie.
5. Once all rooms finish, finalists move automatically into a private final lobby. Their host taps **Start final**. Scores start at zero for another full role cycle. Tied leaders share the title. Eliminated players can stay to see the champions.

Keep the tournament tab open. Refresh the same tab to reconnect. Tournament rosters are fixed after the split. Everyone assigned to a table must be online to start its next round. If a player permanently loses their seat, restart the event with a new office code in a fresh tab. An empty office is cleared after five minutes.

## Automated checks

With the backend running and the loopback origin enabled, run from backend in another terminal

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

For the optional browser tests, restart Vite with .\node_modules\.bin\vite.cmd --host 127.0.0.1 from frontend. From backend run

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe ..\phone_test.py
.\.venv\Scripts\python.exe ..\round_test.py
.\.venv\Scripts\python.exe ..\demo_test.py
.\.venv\Scripts\python.exe ..\tournament_test.py
```

Run npm run build in frontend to check the production bundle. Physical device tests are still needed.
