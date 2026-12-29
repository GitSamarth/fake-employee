"""Match-level state. Round still owns private data and submission checks."""
import secrets
from game import DECK, Round
from bots import play

rng = secrets.SystemRandom()


class Match:
    def __init__(self, players, bots=(), total=5, draw=None):
        self.bots = bots
        self.total = total
        self.number = 0
        self.timer = None
        self.queue = []
        self.draw = draw
        self.used = set()
        self.deck = [] if draw else rng.sample(DECK, total)
        self.names = {p.id: p.name for p in [*players, *bots]}
        self.scores = dict.fromkeys(self.names, 0)
        self.correct = dict.fromkeys(self.names, 0)
        self.guesses = dict.fromkeys(self.names, 0)
        self.current = None
        self.next_round(players)

    def next_round(self, online):
        players = [*online, *self.bots]
        if len(players) < 4:
            self.current.begin("paused")
            return
        ids = [p.id for p in players]
        # Serve returning players still waiting in this cycle before reshuffling.
        if not any(pid in ids for pid in self.queue):
            self.queue = rng.sample(ids, len(ids))
            if self.current and self.queue[0] == self.current.imposter:
                self.queue[0], self.queue[1] = self.queue[1], self.queue[0]
        imposter = next(pid for pid in self.queue if pid in ids)
        self.queue.remove(imposter)
        self.number += 1
        card = self.draw(self.used) if self.draw else self.deck.pop()
        self.used.add(card["answer"])
        self.current = Round(players, imposter, card)

    def advance(self, online):
        if self.current.phase == "reveal" and self.number < self.total:
            self.next_round(online)
        else:
            self.current.advance()
            self.on_phase_start()

    def submit(self, pid, message):
        if message.get("round") != self.number:
            return False
        before = self.current.phase
        accepted = self.current.submit(pid, message)
        if self.current.phase != before:
            self.on_phase_start()
        return accepted

    def on_phase_start(self):
        turn = self.current
        if turn.phase == "reveal":
            for pid, points in turn.points.items():
                self.scores[pid] += points
                self.correct[pid] += int(points == 100)
                self.guesses[pid] += int(points == 150)
        if self.bots:
            play(turn, self.bots)

    def view(self, pid):
        turn = self.current
        if pid not in turn.names and turn.phase not in ("reveal", "finished", "paused"):
            state = {"phase": "waiting", "remaining": 0}
        else:
            state = turn.view(pid)
        state.update(round=self.number, rounds=self.total, demo=bool(self.bots),
                     scores=self.scores.copy(), roster=self.names)
        return state
