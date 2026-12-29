import asyncio
import os
import time
from match import Match
from tournament import Tournament
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from lobby import Player, enter, rooms

app = FastAPI()
origins = [url.strip() for url in os.getenv(
    "FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET"])
GRACE_SECONDS = 60


@app.get("/health")
def health():
    return {"ok": True}


def snapshot(room, pid):
    state = room.public_state()
    if room.parent:
        state["table"] = room.parent.event.info(room)
        state["ready"] = all(p.socket for p in room.players.values())
    if room.game:
        state["game"] = room.game.view(pid)
    return state


async def broadcast(room):
    for player in list(room.players.values()):
        if player.socket:
            table = room.event.locate(player.id) if room.event else room
            table.update_host()
            try:
                await player.socket.send_json(snapshot(table, player.id))
            except (WebSocketDisconnect, RuntimeError):
                continue


def remove(room, player):
    room.players.pop(player.id, None)
    room.update_host()
    if not room.players:
        rooms.pop(room.code, None)
        if room.game and room.game.timer:
            room.game.timer.cancel()


def clear_empty_office(root):
    if not online(root) and rooms.get(root.code) is root:
        for table in root.event.tables + [root.event.final]:
            if table and table.game and table.game.timer:
                table.game.timer.cancel()
        rooms.pop(root.code, None)


async def expire(room, player):
    if player.socket is None and player.id in room.players:
        remove(room, player)
        await broadcast(room)


def reserve_seat(room, player):
    if player.expiry:
        player.expiry.cancel()
    player.expiry = asyncio.get_running_loop().call_later(
        GRACE_SECONDS, lambda: asyncio.create_task(expire(room, player))
    )


def online(room):
    return [p for p in room.players.values() if p.socket]


def start(room, demo=False, equal_turns=False):
    players = online(room)
    if not demo and len(players) < 4:
        return
    for p in list(room.players.values()):
        if not p.socket:
            remove(room, p)
    bots = []
    if demo:
        for name in ("Priya", "Kabir", "Neha", "Arjun"):
            label = name + " · Bot"
            if label.casefold() != players[0].name.casefold():
                bots.append(Player(label, None))
            if len(bots) == 3:
                break
    draw = room.parent.event.draw if room.parent else None
    room.game = Match(players, bots, len(players) if equal_turns or draw else 5, draw)
    schedule(room)


def schedule(room):
    game = room.game
    turn = game.current
    if game.timer:
        game.timer.cancel()
    if turn.phase in ("reveal", "finished", "paused"):
        if room.parent:
            return
        if turn.phase == "finished" or not online(room):
            for player in room.players.values():
                if not player.socket:
                    reserve_seat(room, player)
        return
    delay = max(0, turn.deadline - time.monotonic())
    game.timer = asyncio.get_running_loop().call_later(
        delay, lambda phase=turn.phase: asyncio.create_task(timeout(room, turn, phase))
    )


async def timeout(room, turn, phase):
    game = room.game
    if game and game.current is turn and turn.phase == phase and room.players:
        game.advance(online(room))
        schedule(room)
        await broadcast(room)


async def action(room, player, message):
    game = room.game
    kind = message.get("type")
    host = player.id == room.host
    if not game:
        if not host or kind != "start":
            return
        if room.office:
            if len(online(room)) < 8:
                return
            for p in list(room.players.values()):
                if not p.socket:
                    remove(room, p)
            room.event = Tournament(room)
        else:
            if len(online(room)) < 4 or (room.parent and len(online(room)) != len(room.players)):
                return
            start(room, equal_turns=message.get("equal") is True)
    elif game.current.phase == "reveal":
        if not host or message.get("round") != game.number:
            return
        if kind == "end" and not room.parent and not game.bots and len(online(room)) < 4:
            game.current.begin("finished")
        elif kind == "next":
            if game.number < game.total:
                required = len(room.players) if room.parent else 4
                if len(online(room)) + len(game.bots) < required:
                    return
            game.advance(online(room))
        else:
            return
        schedule(room)
        if room.parent and game.current.phase == "finished":
            room.parent.event.complete(room)
            await broadcast(room.parent)
            return
    elif game.current.phase == "finished":
        if not host or room.parent:
            return
        if kind == "lobby" and not game.bots:
            room.game = None
        elif kind == "replay":
            start(room, demo=bool(game.bots), equal_turns=game.total != 5)
        else:
            return
    elif (game.bots and host and kind == "skip" and game.current.phase == "discuss"
          and message.get("round") == game.number):
        game.advance(online(room))
        schedule(room)
    else:
        phase = game.current.phase
        if not game.submit(player.id, message):
            return
        if game.current.phase != phase:
            schedule(room)
        else:
            await player.socket.send_json(snapshot(room, player.id))
            return
    await broadcast(room)


@app.websocket("/ws")
async def connect(ws: WebSocket):
    if ws.headers.get("origin") not in origins:
        await ws.close(code=1008)
        return
    await ws.accept()
    try:
        data = await asyncio.wait_for(ws.receive_json(), timeout=12)
        if not isinstance(data, dict):
            raise ValueError("Invalid request.")
        room, player = enter(data, ws)
        if data.get("type") == "demo":
            start(room, demo=True)
    except ValueError as error:
        await ws.send_json({"type": "error", "message": str(error)})
        await ws.close()
        return
    except (TimeoutError, WebSocketDisconnect):
        return

    leaving = False
    try:
        # Credentials are sent only on the owning connection.
        await ws.send_json({"type": "seat", "code": room.code,
                            "id": player.id, "token": player.token})
        await broadcast(room)
        while player.socket is ws:
            message = await ws.receive_json()
            if player.socket is not ws:
                break
            if message == {"type": "leave"}:
                leaving = True
                break
            if isinstance(message, dict):
                table = room.event.locate(player.id) if room.event else room
                await action(table, player, message)
    except (WebSocketDisconnect, ValueError):
        pass
    finally:
        # An old socket closing after a reconnect must not remove the new seat.
        if player.socket is ws:
            player.socket = None
            room.update_host()
            if room.event:
                room.event.locate(player.id).update_host()
                if not online(room):
                    asyncio.get_running_loop().call_later(300, clear_empty_office, room)
            elif leaving:
                remove(room, player)
            elif not room.game or room.game.current.phase == "finished":
                reserve_seat(room, player)
            if room.players and room.game and room.game.current.phase == "reveal" and not online(room):
                schedule(room)
            await broadcast(room)
        if leaving:
            await ws.close()
