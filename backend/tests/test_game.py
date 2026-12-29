import json
import time
import unittest
from types import SimpleNamespace
from game import Round, DECK, caught, score

IDS = "abcd"


class GameTests(unittest.TestCase):
    def setUp(self):
        self.game = Round([SimpleNamespace(id=i, name=i.upper()) for i in IDS])
        self.game.imposter = "a"

    def test_deck(self):
        self.assertEqual(len(DECK), 20)
        for card in DECK:
            self.assertEqual(len(set(card["choices"])), 4)
            self.assertIn(card["answer"], card["choices"])

    def test_tie_escape_and_correct_voters(self):
        votes = dict(a="b", b="a", c="a", d="b")
        self.assertFalse(caught(votes, "a"))
        self.assertEqual(score(IDS, "a", votes, True), dict(a=300,b=100,c=100,d=0))

    def test_no_votes_or_employee_leading(self):
        for votes in ({}, dict(a="c", b="c", c="a")):
            self.assertEqual(score(IDS, "a", votes, False)["a"], 300)
        self.game.begin("vote")
        self.game.advance()
        self.assertEqual(self.game.phase, "reveal")

    def test_plurality_and_guess(self):
        votes = dict(a="b", b="a", c="a")
        self.assertTrue(caught(votes, "a"))
        self.assertEqual(score(IDS, "a", votes, True), dict(a=150,b=100,c=100,d=0))
        self.assertEqual(score(IDS, "a", votes, False), dict(a=0,b=100,c=100,d=0))

    def test_self_duplicate_unknown_and_late_votes(self):
        g = self.game
        g.begin("vote")
        for target in ("b", "z", []):
            self.assertFalse(g.submit("b", dict(type="vote", target=target)))
        self.assertTrue(g.submit("b", dict(type="vote", target="a")))
        self.assertFalse(g.submit("b", dict(type="vote", target="c")))
        g.deadline = time.monotonic() - 1
        self.assertFalse(g.submit("c", dict(type="vote", target="a")))
        self.assertEqual(g.votes, {"b":"a"})

    def test_reaction_validation_and_lock(self):
        g = self.game
        g.begin("react")
        for word in ("two words", "😂", "a"*21, "https://example.org", ""):
            self.assertFalse(g.submit("b", dict(type="react", emoji="😭", word=word)))
        clue = dict(type="react", emoji="😭", word="Panic")
        self.assertTrue(g.submit("b", clue))
        self.assertFalse(g.submit("b", clue))
        self.assertNotIn("Panic", json.dumps(g.view("a")))
        g.advance()
        self.assertEqual(list(g.view("a")["clues"]), ["b"])

    def test_private_views_and_missed_guess(self):
        g = self.game
        for phase in ("private", "react", "discuss", "vote"):
            g.begin(phase)
            self.assertNotIn(g.card["answer"], json.dumps(g.view("a"), ensure_ascii=False))
            self.assertNotIn("imposter", g.view("b"))
            self.assertNotIn("choices", g.view("b"))
        g.submit("b", dict(type="vote", target="a"))
        self.assertNotIn("votes", g.view("a"))
        g.advance()
        self.assertEqual(g.phase, "guess")
        self.assertNotIn("choices", g.view("b"))
        self.assertEqual(set(g.view("a")["choices"]), set(g.card["choices"]))
        self.assertFalse(g.submit("b", dict(type="guess", choice=g.card["answer"])))
        g.advance()
        self.assertEqual(g.points["a"], 0)
        self.assertEqual(g.view("b")["totals"], {"a":1})
        self.assertNotIn("votes", g.view("b"))

    def test_wrong_guess_cannot_change(self):
        g = self.game
        g.votes = {"b":"a"}
        g.begin("guess")
        wrong = next(c for c in g.choices if c != g.card["answer"])
        self.assertTrue(g.submit("a", dict(type="guess", choice=wrong)))
        self.assertFalse(g.submit("a", dict(type="guess", choice=g.card["answer"])))
        g.advance()
        self.assertEqual(g.points["a"], 0)
