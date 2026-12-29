import json
"""Optional browser smoke test. Start both servers before running."""
from playwright.sync_api import sync_playwright, expect
import os

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    pages = []
    frames = [[] for _ in range(4)]
    def watch(socket, index):
        if socket.url.endswith("/ws"):
            socket.on("framereceived", lambda raw: frames[index].append(json.loads(raw)))

    for index, name in enumerate(["Samarth", "Priya", "Aman", "Neha"]):
        page = browser.new_page(viewport={"width": 320 + index*32, "height": 740},
                                is_mobile=True, has_touch=True)
        pages.append(page)
        page.on("websocket", lambda socket, i=index: watch(socket, i))
        page.goto("http://127.0.0.1:5173")
        if index:
            page.get_by_text("Join room", exact=True).tap()
            page.get_by_label("Room code").fill(code.lower())
        page.get_by_label("Nickname").fill(name)
        page.locator(".primary").tap()
        expect(page.locator("strong")).to_be_visible()
        code = page.locator("strong").inner_text()
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
    for page in pages:
        expect(page.get_by_role("status")).to_contain_text("Team ready")
    host = pages[0]
    host.get_by_text("Start game").tap()
    imposters, situations = [], set()
    for number in range(1, 6):
        for page in pages:
            expect(page.locator("h1")).to_have_text("Keep this private", timeout=12000)
        roles = [messages[-1]["game"] for messages in frames]
        fake = [i for i, g in enumerate(roles) if g["role"] == "Imposter"]
        assert len(fake) == 1
        f = fake[0]
        imposters.append(f)
        situation = roles[(f+1)%4]["situation"]
        situations.add(situation)
        assert all(g["situation"] == situation for i,g in enumerate(roles) if i != f)
        assert "situation" not in roles[f]
        for page in pages:
            expect(page.locator("h1")).to_have_text("Your reaction", timeout=7500)
            page.get_by_text("😭", exact=True).tap()
            page.get_by_placeholder("Your clue").fill("Oops")
            page.get_by_text("Lock reaction").tap()
        if number == 1:
            pages[f].reload()
            expect(pages[f].locator("h1")).to_have_text("Talk it over")
            assert situation not in json.dumps(frames[f], ensure_ascii=False)
        for i, page in enumerate(pages):
            expect(page.locator("h1")).to_have_text("Who’s bluffing?", timeout=50000)
            page.locator(".choice").nth(f if i != f else (f+1)%4).tap()
            expect(page.get_by_text("Vote locked", exact=True)).to_be_visible()
            if i == 0:
                expect(page.locator(".choice.picked")).to_have_count(1)
                expect(pages[1].locator(".choice.picked")).to_have_count(0)
        for i, page in enumerate(pages):
            expect(page.locator("h1")).to_have_text("Last chance")
            assert ("choices" in frames[i][-1]["game"]) == (i == f)
        pages[f].get_by_text(situation, exact=True).tap()
        expect(pages[f].get_by_text("Guess locked.")).to_be_visible()
        for page in pages:
            expect(page.locator("h1")).to_have_text("The reveal", timeout=12000)
            expect(page.get_by_text("+150", exact=True)).to_have_count(1)
            expect(page.get_by_text("+100", exact=True)).to_have_count(3)
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
        assert sum(frames[0][-1]["game"]["scores"].values()) == number*450
        label = "Next round" if number < 5 else "Show standings"
        hosts = [p for p in pages if p.get_by_text(label, exact=True).is_visible()]
        assert len(hosts) == 1
        hosts[0].get_by_text(label, exact=True).tap()
        print("PASS: team round", number, flush=True)
    assert len(set(imposters[:4])) == 4 and imposters[3] != imposters[4]
    assert len(situations) == 5
    for page in pages:
        expect(page.locator("h1")).to_have_text("Final standings", timeout=12000)
        expect(page.get_by_text("600", exact=True)).to_be_visible()
    hosts = [p for p in pages if p.get_by_text("Play again").is_visible()]
    assert len(hosts) == 1
    hosts[0].get_by_text("Play again").tap()
    for i, page in enumerate(pages):
        expect(page.locator("h1")).to_have_text("Keep this private")
        assert sum(frames[i][-1]["game"]["scores"].values()) == 0
    print("PASS: five unique cards, rotation, final scores and replay")
    browser.close()
