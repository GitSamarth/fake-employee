import json
import secrets
import time
from collections import Counter
from pathlib import Path

DECK = json.loads(Path(__file__).with_name("scenarios.json").read_text(encoding="utf8"))
SECONDS = dict(private=5, react=20, discuss=45, vote=15, guess=10)
EMOJIS = "😭 😂 😱 💀 🙏 🤯 😬 🙃 😅 🤦 😡 👀".split()


def caught(votes, imposter):
    leaders = Counter(votes.values()).most_common(2)
    return bool(leaders and leaders[0][0] == imposter and
                (len(leaders) == 1 or leaders[0][1] > leaders[1][1]))


def score(players, imposter, votes, correct_guess):
    points = {pid: 100 if votes.get(pid) == imposter else 0 for pid in players}
    if caught(votes, imposter):
        points[imposter] = 150 if correct_guess else 0
    else:
        points[imposter] = 300
    return points


class Round:
    def __init__(self, players, imposter=None, card=None):
        self.names = {p.id: p.name for p in players}
        self.imposter = imposter or secrets.choice(list(self.names))
        self.card = card or secrets.choice(DECK)
        self.choices = secrets.SystemRandom().sample(self.card["choices"], 4)
        self.clues = {}
        self.votes = {}
        self.guess = None
        self.points = {}
        self.begin("private")

    def begin(self, phase):
        self.phase = phase
        self.deadline = time.monotonic() + SECONDS.get(phase, 0)

    def advance(self):
        if self.phase == "vote" and caught(self.votes, self.imposter):
            self.begin("guess")
        elif self.phase in ("vote", "guess"):
            self.points = score(self.names, self.imposter, self.votes,
                                self.guess == self.card["answer"])
            self.begin("reveal")
        else:
            next_phase = {"private": "react", "react": "discuss",
                          "discuss": "vote", "reveal": "finished"}
            self.begin(next_phase[self.phase])

    def submit(self, pid, data):
        if pid not in self.names or time.monotonic() >= self.deadline:
            return False
        if data.get("type") != self.phase:
            return False
        if self.phase == "react" and pid not in self.clues:
            word, emoji = data.get("word"), data.get("emoji")
            if (not isinstance(word, str) or not 1 <= len(word) <= 20
                    or not word.isalpha() or emoji not in EMOJIS):
                return False
            self.clues[pid] = {"word": word, "emoji": emoji}
            if len(self.clues) == len(self.names):
                self.advance()
        elif self.phase == "vote" and pid not in self.votes:
            target = data.get("target")
            if not isinstance(target, str) or target == pid or target not in self.names:
                return False
            self.votes[pid] = target
            if len(self.votes) == len(self.names):
                self.advance()
        elif self.phase == "guess" and pid == self.imposter and self.guess is None:
            if data.get("choice") not in self.choices:
                return False
            self.guess = data["choice"]
        else:
            return False
        return True

    def view(self, pid):
        # Construct a fresh payload for just this phone at each phase.
        state = {"phase": self.phase, "names": self.names,
                 "remaining": max(0, self.deadline - time.monotonic())}
        fake = pid == self.imposter
        if self.phase in ("private", "react"):
            state["role"] = "Imposter" if fake else "Employee"
            if fake:
                state["category"] = self.card["category"]
            else:
                state["situation"] = self.card["answer"]
        if self.phase == "react":
            state.update(emojis=EMOJIS, locked=pid in self.clues)
        if self.phase in ("discuss", "vote"):
            state["clues"] = self.clues
        if self.phase in ("vote", "guess", "reveal") and pid in self.votes:
            state["myVote"] = self.votes[pid]
        if self.phase == "vote":
            state["locked"] = pid in self.votes
        if self.phase == "guess" and fake:
            state.update(choices=self.choices, locked=self.guess is not None)
        if self.phase in ("reveal", "finished"):
            state.update(imposter=self.imposter, caught=caught(self.votes, self.imposter),
                         situation=self.card["answer"], guess=self.guess,
                         totals=dict(Counter(self.votes.values())), points=self.points)
        return state
