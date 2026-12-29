import asyncio
import unittest
from unittest.mock import patch

from game import SECONDS
from lobby import Player, Room
from main import action


class Phone:
    def __init__(self):
        self.phases = []

    async def send_json(self, data):
        self.phases.append(data["game"]["phase"] if "game" in data else "lobby")


class TimerTests(unittest.IsolatedAsyncioTestCase):
    async def test_host_controls_and_all_abstain(self):
        players = [Player(str(i), Phone()) for i in range(4)]
        host, guest = players[:2]
        room = Room("ABCDE", {p.id:p for p in players[:3]}, host.id)
        await action(room, host, {"type":"start"})
        self.assertIsNone(room.game)
        room.players[players[3].id] = players[3]
        await action(room, guest, {"type":"start"})
        self.assertIsNone(room.game)

        # Speed up only this test, with no client-controlled time settings.
        with patch.dict(SECONDS, {phase:0.02 for phase in SECONDS}):
            await action(room, host, {"type":"start"})
            async with asyncio.timeout(2):
                for number in range(1, 6):
                    while room.game.current.phase != "reveal":
                        await asyncio.sleep(0.01)
                    await asyncio.sleep(0.03)
                    self.assertEqual(room.game.current.phase, "reveal")
                    msg = dict(type="next", round=number)
                    await action(room, guest, msg)
                    await action(room, host, dict(type="next", round=number-1))
                    self.assertEqual(room.game.current.phase, "reveal")
                    await action(room, host, msg)
        self.assertEqual(host.socket.phases, [
            "private", "react", "discuss", "vote", "reveal"
        ] * 5 + ["finished"])
        self.assertEqual(room.game.current.points[room.game.current.imposter], 300)
        self.assertEqual(sum(room.game.scores.values()), 1500)
        await action(room, guest, {"type":"lobby"})
        self.assertIsNotNone(room.game)
        await action(room, host, {"type":"lobby"})
        self.assertIsNone(room.game)
