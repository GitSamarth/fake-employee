import unittest
from lobby import Player, Room
from main import action, snapshot
from match import Match
from tournament import Tournament, rank


def office(size):
    players = [Player(str(i), object()) for i in range(size)]
    root = Room("ABCDE", {p.id:p for p in players}, office=True)
    root.event = Tournament(root)
    return root.event


class TournamentTests(unittest.TestCase):
    def test_balanced_rooms(self):
        for size in range(8, 51):
            event = office(size)
            sizes = [len(t.players) for t in event.tables]
            self.assertTrue(2 <= len(sizes) <= 5)
            self.assertTrue(min(sizes) >= 4 and max(sizes) <= 10)
            self.assertLessEqual(max(sizes) - min(sizes), 1)
            self.assertEqual(sum(sizes), size)

    def test_deck_recycles_and_qualification_is_stable(self):
        event = office(50)
        for table in event.tables:
            table.game = Match(list(table.players.values()), total=10, draw=event.draw)
        for number in range(1, 11):
            cards = [t.game.current.card["answer"] for t in event.tables]
            self.assertEqual(len(set(cards)), 5)
            if number == 4:
                self.assertFalse(event.unseen)
            for table in event.tables:
                players = list(table.players.values())
                for _ in range(5):
                    table.game.advance(players)
        for table in event.tables:
            self.assertEqual(len(table.game.used), 10)
            event.complete(table)
            pair = event.winners[table.label]
            self.assertTrue(event.draws[table.label])
            event.complete(table)
            self.assertEqual(event.winners[table.label], pair)
        self.assertEqual(len(event.final.players), 10)
        final = Match(list(event.final.players.values()), total=10, draw=event.draw)
        self.assertEqual(sum(final.scores.values()), 0)

    def test_tiebreak_priority(self):
        game = Match(list(office(8).tables[0].players.values()))
        a,b,c,d = game.names
        game.scores.update({a:400, b:300, c:300, d:300})
        game.correct[b] = 1
        game.guesses[c] = 2
        self.assertEqual(rank(game), ([a,b], False))
        game.correct[c] = 1
        self.assertEqual(rank(game), ([a,c], False))

    def test_vote_is_private_even_for_last_voter(self):
        table = office(8).tables[0]
        table.game = Match(list(table.players.values()))
        turn = table.game.current
        turn.begin("vote")
        ids = list(turn.names)
        for i, pid in enumerate(ids):
            target = ids[(i+1)%4]
            self.assertTrue(turn.submit(pid, dict(type="vote", target=target)))
            self.assertEqual(snapshot(table, pid)["game"]["myVote"], target)
            if i == 0:
                self.assertNotIn("myVote", snapshot(table, target)["game"])
        self.assertEqual(turn.phase, "reveal")
        for i, pid in enumerate(ids):
            state = snapshot(table, pid)["game"]
            self.assertEqual(state["myVote"], ids[(i+1)%4])
            self.assertNotIn("votes", state)


class HostTests(unittest.IsolatedAsyncioTestCase):
    async def test_disconnect_at_reveal(self):
        class Phone:
            async def send_json(self, state):
                self.state = state
        table = office(8).tables[0]
        players = list(table.players.values())
        for p in players:
            p.socket = Phone()
        table.game = Match(players, total=4)
        for _ in range(4):
            table.game.advance(players)
        previous = table.host
        table.players[previous].socket = None
        table.update_host()
        host = table.players[table.host]
        self.assertNotEqual(previous, table.host)
        await action(table, host, dict(type="next", round=1))
        self.assertEqual(table.game.current.phase, "reveal")
        table.players[previous].socket = Phone()
        table.update_host()
        self.assertEqual(table.game.current.phase, "reveal")
        await action(table, host, dict(type="next", round=1))
        self.assertEqual(table.game.number, 2)
        table.game.timer.cancel()
