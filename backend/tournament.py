"""One office lobby owns all connections. Tables share the same Player objects."""
import math
from game import DECK
from lobby import Room
from match import rng


def rank(game):
    # Shuffle before the stable sort so exact ties are decided by a single draw.
    ids = rng.sample(list(game.names), len(game.names))
    def key(pid):
        return game.scores[pid], game.correct[pid], game.guesses[pid]
    ids.sort(key=key, reverse=True)
    return ids[:2], key(ids[1]) == key(ids[2])


class Tournament:
    def __init__(self, root):
        self.root = root
        players = list(root.players.values())
        count = max(2, math.ceil(len(players) / 10))
        self.tables = []
        self.final = None
        self.winners = {}
        self.draws = {}
        self.deck = []
        self.unseen = {card["answer"] for card in DECK}
        for i in range(count):
            self.tables.append(self.table(f"Qualifier {i+1}", players[i::count]))

    def table(self, label, players):
        room = Room(self.root.code, {p.id:p for p in players}, parent=self.root, label=label)
        room.update_host()
        return room

    def draw(self, used):
        # Prefer new cards across the office, then avoid repeats within this table.
        active = {t.game.current.card["answer"] for t in self.tables
                  if t.game and t.game.current.phase != "finished"}
        candidates = [c for c in self.deck if c["answer"] not in used | active]
        if not candidates:
            self.deck = rng.sample(DECK, len(DECK))
            active = {t.game.current.card["answer"] for t in self.tables
                  if t.game and t.game.current.phase != "finished"}
        candidates = [c for c in self.deck if c["answer"] not in used | active]
        fresh = [c for c in candidates if c["answer"] in self.unseen]
        card = (fresh or candidates)[0]
        self.deck.remove(card)
        self.unseen.discard(card["answer"])
        return card

    def locate(self, pid):
        if self.final and pid in self.final.players:
            return self.final
        return next(t for t in self.tables if pid in t.players)

    def complete(self, table):
        if table is self.final or table.label in self.winners:
            return
        winners, drawn = rank(table.game)
        self.winners[table.label] = winners
        self.draws[table.label] = drawn
        if len(self.winners) == len(self.tables):
            finalists = [self.root.players[pid] for pair in self.winners.values() for pid in pair]
            self.final = self.table("Office final", finalists)

    def info(self, table):
        state = dict(label=table.label, completed=len(self.winners), count=len(self.tables),
                     final=table is self.final, drawn=self.draws.get(table.label, False),
                     winners=self.winners.get(table.label, []))
        if table is self.final:
            state["drawn"] = any(self.draws.values())
        if self.final and self.final.game and self.final.game.current.phase == "finished":
            game = self.final.game
            high = max(game.scores.values())
            state["champions"] = [game.names[p] for p,s in game.scores.items() if s == high]
        return state
