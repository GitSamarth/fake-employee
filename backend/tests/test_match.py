import unittest
from lobby import Player
from match import Match
from bots import ASSOCIATIONS, BLUFFS
from game import DECK


def team(size):
    return [Player(str(i), None) for i in range(size)]


def abstain(match, players):
    for phase in ("private", "react", "discuss", "vote"):
        assert match.current.phase == phase
        match.advance(players)
    assert match.current.phase == "reveal"


class MatchTests(unittest.TestCase):
    def test_equal_turns_for_every_size(self):
        for size in range(4, 11):
            players = team(size)
            match = Match(players, total=size)
            roles, cards = set(), set()
            for _ in players:
                roles.add(match.current.imposter)
                cards.add(match.current.card["answer"])
                abstain(match, players)
                match.advance(players)
            self.assertEqual(len(cards), size)
            self.assertEqual(len(roles), size)
            self.assertEqual(set(match.scores.values()), {300})
            self.assertEqual(match.current.phase, "finished")

    def test_pause_resume_preserves_points_and_deck(self):
        players = team(4)
        match = Match(players)
        abstain(match, players)
        match.advance(players[:3])
        self.assertEqual(match.current.phase, "paused")
        self.assertEqual(match.number, 1)
        self.assertEqual(len(match.deck), 4)
        match.next_round(players)
        self.assertEqual(match.number, 2)
        self.assertEqual(sum(match.scores.values()), 300)
        match.advance(players)
        self.assertFalse(match.submit(players[0].id, dict(type="react", round=1,
                                                          word="Oops", emoji="😭")))

    def test_returning_observer_has_no_card(self):
        players = team(5)
        match = Match(players)
        abstain(match, players)
        match.advance(players[:4])
        view = match.view(players[4].id)
        self.assertEqual(view["phase"], "waiting")
        for key in ["situation", "role", "category", "choices"]:
            self.assertNotIn(key, view)

    def test_bot_privacy_and_actions(self):
        self.assertEqual(len(ASSOCIATIONS), len(DECK))
        human, *bots = team(4)
        match = Match([human], bots)
        turn = match.current
        turn.imposter = bots[0].id
        match.advance([human])
        self.assertEqual(len(turn.clues), 3)
        self.assertIn(turn.clues[bots[0].id]["word"], BLUFFS)
        self.assertNotIn("clues", match.view(human.id))
        match.advance([human])
        match.advance([human])
        self.assertEqual(len(turn.votes), 3)
        self.assertTrue(all(pid != target for pid, target in turn.votes.items()))
        turn.votes = {human.id: turn.imposter}
        match.advance([human])
        self.assertIn(turn.guess, turn.choices)
        self.assertNotIn("choices", match.view(human.id))
