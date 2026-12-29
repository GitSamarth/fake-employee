"""Demo opponents use only their own phone view to choose an action."""
import secrets
from game import DECK

# Three original associations for each situation, in card order.
WORDS = [
    "Regret Archive Undo", "Offline Signal Backup", "Microphone Echo Repeat",
    "Fridge Mystery Crumbs", "Sleep Snooze Coffee", "Frosting Access Slice",
    "Paper Stack Toner", "Keyboard Paws Trouble", "Tabs History Close",
    "Spill Mug Mop", "Welcome Badge Exit", "Rename Draft Revision",
    "Pose Rush Retake", "Vacation Calendar Wait", "Booking Clash Relocate",
    "Delivery Cardboard Packaging", "Ride Stranded Taxi", "Slides Quote Edit",
    "Outfit Awkward Roar", "Hangup Ring Apology",
]
ASSOCIATIONS = {card["answer"]: words.split() for card, words in zip(DECK, WORDS)}
BLUFFS = ["Monday", "Panic", "Oops", "Help", "Classic", "Again"]


def decide(view, pid, index):
    phase = view["phase"]
    if phase == "react":
        words = ASSOCIATIONS.get(view.get("situation"))
        word = words[index] if words else secrets.choice(BLUFFS)
        return dict(type="react", word=word, emoji=secrets.choice(view["emojis"]))
    if phase == "vote":
        others = [target for target in view["names"] if target != pid]
        return dict(type="vote", target=secrets.choice(others))
    if phase == "guess" and "choices" in view:
        return dict(type="guess", choice=secrets.choice(view["choices"]))


def play(turn, bots):
    for index, bot in enumerate(bots):
        message = decide(turn.view(bot.id), bot.id, index)
        if message:
            turn.submit(bot.id, message)
