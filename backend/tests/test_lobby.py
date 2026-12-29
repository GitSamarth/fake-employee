"""Integration tests against a running local server with default origins."""
import json
import unittest
from websockets.sync.client import connect
from websockets.exceptions import InvalidStatus

URL = "ws://127.0.0.1:8000/ws"
ORIGIN = "http://127.0.0.1:5173"


def receive(socket):
    return json.loads(socket.recv(timeout=3))


class LobbyTests(unittest.TestCase):
    def request(self, **data):
        socket = connect(URL, origin=ORIGIN, proxy=None, max_queue=64)
        self.addCleanup(socket.close)
        socket.send(json.dumps(data))
        return socket, receive(socket)

    def test_origin(self):
        with self.assertRaises(InvalidStatus) as result:
            connect(URL, origin="https://untrusted.example", proxy=None, max_queue=64)
        self.assertEqual(result.exception.response.status_code, 403)

    def test_capacity_and_readiness(self):
        host, seat = self.request(type="create", name="Sam")
        code = seat["code"]
        self.assertFalse(receive(host)["ready"])
        _, error = self.request(type="join", code=code, name=" sam ")
        self.assertEqual(error["type"], "error")
        for size in range(2, 11):
            guest, _ = self.request(type="join", code=code, name=str(size))
            state = receive(guest)
            self.assertEqual(len(state["players"]), size)
            self.assertEqual(state["ready"], size >= 4)
        _, error = self.request(type="join", code=code, name="Eleven")
        self.assertIn("full", error["message"])

    def test_private_credentials_and_handoff(self):
        host, seat = self.request(type="create", name="Sam")
        receive(host)
        guest, other = self.request(type="join", code=seat["code"], name="Aman")
        state = receive(guest)
        self.assertNotIn(seat["token"], json.dumps([other, state]))
        self.assertNotIn(other["token"], json.dumps(receive(host)))
        for player in state["players"]:
            self.assertEqual(set(player), {"id", "name", "online"})
        resume = dict(seat, type="resume")
        _, error = self.request(**dict(resume, token="wrong"))
        self.assertEqual(error["type"], "error")
        host.close()
        self.assertEqual(receive(guest)["host"], other["id"])
        new, restored = self.request(**resume)
        self.assertEqual(restored, seat)
        self.assertEqual(len(receive(new)["players"]), 2)
        receive(guest)
        guest.send(json.dumps({"type": "leave"}))
        self.assertEqual(receive(new)["host"], seat["id"])
