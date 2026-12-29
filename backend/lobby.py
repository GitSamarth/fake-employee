from match import Match
from asyncio import TimerHandle
import secrets
from dataclasses import dataclass, field
from fastapi import WebSocket

rooms = {}
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


@dataclass
class Player:
    name: str
    socket: WebSocket | None
    expiry: TimerHandle | None = None
    id: str = field(default_factory=lambda: secrets.token_hex(8))
    token: str = field(default_factory=lambda: secrets.token_urlsafe(32))


@dataclass
class Room:
    code: str
    players: dict[str, Player] = field(default_factory=dict)
    host: str | None = None
    game: Match | None = None

    office: bool = False
    event: object | None = None
    parent: "Room | None" = None
    label: str = ""

    def update_host(self):
        online = [p.id for p in self.players.values() if p.socket]
        if self.host not in online:
            self.host = online[0] if online else None

    def public_state(self):
        # Explicit allowlist. Never serialize a Player or Room directly.
        return {
            "type": "lobby", "code": self.code, "host": self.host,
            "office": self.office,
            "ready": sum(p.socket is not None for p in self.players.values()) >= (8 if self.office else 4),
            "players": [
                {"id": p.id, "name": p.name, "online": p.socket is not None}
                for p in self.players.values()
            ],
        }


def enter(data, socket):
    action = data.get("type")
    code = str(data.get("code", "")).strip().upper()
    room = rooms.get(code)
    if action == "resume":
        player = room.players.get(str(data.get("id"))) if room else None
        token = data.get("token")
        if not player or not isinstance(token, str) or not secrets.compare_digest(
            player.token.encode(), token.encode()
        ):
            raise ValueError("Seat expired. Join again.")
        if player.expiry:
            player.expiry.cancel()
        player.socket = socket
    else:
        name = data.get("name")
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 18 or not name.isprintable():
            raise ValueError("Use a nickname of 1–18 characters.")
        name = name.strip()
        if action in ("create", "demo", "office"):
            while True:
                code = "".join(secrets.choice(ALPHABET) for _ in range(5))
                if code not in rooms:
                    break
            room = rooms[code] = Room(code, office=action == "office")
        elif action != "join" or not room:
            raise ValueError("Room not found. Check the code.")
        if room.game or room.event:
            raise ValueError("Match in progress. Wait for the host to reopen the lobby.")
        if len(room.players) >= (50 if room.office else 10):
            raise ValueError("This room is full.")
        if any(p.name.casefold() == name.casefold() for p in room.players.values()):
            raise ValueError("That nickname is taken.")
        player = Player(name, socket)
        room.players[player.id] = player
    room.update_host()
    return room, player
