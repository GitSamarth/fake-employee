# Walkthrough for the reviewer

Start with the solo demo. Keep one browser tab on the game and a second window open in the editor.

## Follow a vote from tap to scoreboard

1. In [App.jsx](../frontend/src/App.jsx), React chooses an entry form, lobby or round screen based on the latest room state. A component is a function that describes what the screen should show.
2. In [Round.jsx](../frontend/src/Round.jsx), a tap sends the target ID. The green highlight depends on the server's private `myVote` field. The last voter still gets confirmation if voting ends immediately.
3. In [useRoom.js](../frontend/src/useRoom.js), `useRef` keeps the same socket between renders. `useState` stores the latest snapshot and causes React to redraw. A refresh restores the seat ID and secret from sessionStorage. The browser sends the round number so old submissions can be rejected.
4. In [main.py](../backend/main.py), FastAPI checks the WebSocket origin. The socket identifies the voter. The server routes the action to the right room and sends each phone its own snapshot.
5. In [game.py](../backend/game.py), `Round.submit` checks the phase, server deadline, target and duplicate votes. A unique lead catches the imposter. Show `Round.view` to explain why the imposter receives a category instead of a situation.
6. In [match.py](../backend/match.py), the reveal adds points once. A shuffled role queue prevents immediate repeats across full cycles. The host controls when the next round begins.

## Explain the other modes

- [lobby.py](../backend/lobby.py) holds room and player records, including host transfer and seat recovery.
- [bots.py](../backend/bots.py) gives each bot its own view. Employee bots use associations, imposter bots bluff, and the server validates their actions.
- [tournament.py](../backend/tournament.py) balances tables, shares one deck and advances two players per qualifier. The final creates a new match with zero scores. The [tournament tests](../backend/tests/test_tournament.py) cover 8–50 players, tie-breaks and a disconnect during reveal.

## Demonstrate one tradeoff

Refresh a guest tab while the clock runs. The server returns the remaining time instead of restarting the phase. Restarting the server would lose the room. Keeping one worker made it possible to run the assignment without a database. Multiple workers would need shared state and coordinated timers.
