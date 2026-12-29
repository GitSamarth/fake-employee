"""Play five solo rounds against the three server bots."""
import json
import os
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(viewport={"width": 375, "height": 740}, is_mobile=True, has_touch=True)
    messages = []

    def watch(socket):
        if socket.url.endswith("/ws"):
            socket.on("framereceived", lambda raw: messages.append(json.loads(raw)))

    page.on("websocket", watch)
    page.goto("http://127.0.0.1:5173")
    page.get_by_text("Try solo demo", exact=False).tap()
    for number in range(1, 6):
        expect(page.locator("h1")).to_have_text("Keep this private", timeout=12000)
        if number == 2:
            page.reload()
        expect(page.locator("h1")).to_have_text("Your reaction", timeout=9000)
        page.get_by_text("😭", exact=True).tap()
        page.get_by_placeholder("Your clue").fill("Oops")
        page.get_by_text("Lock reaction").tap()
        expect(page.locator(".choice")).to_have_count(4)
        state = messages[-1]["game"]
        assert state["demo"] and len(state["clues"]) == 4 and state["round"] == number
        page.get_by_text("Skip to voting").tap()
        expect(page.locator("h1")).to_have_text("Who’s bluffing?")
        page.locator(".choice:enabled").first.tap()
        expect(page.locator("h1")).not_to_have_text("Who’s bluffing?")
        if "choices" in messages[-1]["game"]:
            page.locator(".choice").first.tap()
        expect(page.locator("h1")).to_have_text("The reveal", timeout=12000)
        assert sum(messages[-1]["game"]["totals"].values()) == 4
        expect(page.get_by_text("Vote locked", exact=True)).to_be_visible()
        page.get_by_text("Next round" if number < 5 else "Show standings", exact=True).tap()
        print("PASS: demo round", number, flush=True)
    expect(page.locator("h1")).to_have_text("Final standings", timeout=12000)
    page.get_by_text("Play again").tap()
    expect(page.locator("h1")).to_have_text("Keep this private")
    page.get_by_text("Exit demo").tap()
    expect(page.get_by_text("Try solo demo", exact=False)).to_be_visible()
    print("PASS: demo replay and exit")
    browser.close()
