"""Browser test. Start Vite and FastAPI first. Uses eight separate phone sessions."""
import os
from playwright.sync_api import sync_playwright, expect


def button(page, label):
    return page.get_by_role("button", name=label, exact=True)


def hosts(pages, label, expected):
    visible = [page for page in pages if button(page, label).is_visible()]
    assert len(visible) == expected, (label, len(visible))
    return visible


def run_stage(pages, label, count):
    for host in hosts(pages, label, count):
        button(host, label).tap()
    for number in range(1, 5):
        # Let every phase expire. Shared scores force the random cutoff draw.
        for page in pages:
            expect(page.locator("h1")).to_have_text("The reveal", timeout=110000)
        advance = "Show standings" if number == 4 else "Next round"
        leaders = hosts(pages, advance, count)
        for host in leaders:
            button(host, advance).tap()
        if number != 4:
            for page in pages:
                expect(page.locator("h1")).not_to_have_text("The reveal")
        print("PASS", label, number, flush=True)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    pages = []
    for i in range(8):
        page = browser.new_page(viewport={"width":375,"height":760}, is_mobile=True, has_touch=True)
        pages.append(page)
        page.goto("http://127.0.0.1:5173")
        button(page, "Join room" if i else "Tournament").tap()
        page.get_by_label("Nickname").fill("Player"+str(i))
        if i:
            page.get_by_label("Room code").fill(code)
        page.locator(".primary").tap()
        expect(page.locator("strong")).to_be_visible()
        code = page.locator("strong").inner_text()
    button(pages[0], "Split into rooms").tap()
    for page in pages:
        expect(page.locator("li")).to_have_count(4)
    run_stage(pages, "Start qualifier", 2)
    for page in pages:
        expect(page.get_by_text("The reveal", exact=True)).not_to_be_visible()
    finalists = [p for p in pages if p.get_by_text("Office final", exact=True).is_visible()]
    assert len(finalists) == 4
    for page in finalists:
        expect(page.locator("li")).to_have_count(4)
    run_stage(finalists, "Start final", 1)
    for page in pages:
        expect(page.get_by_text("Office champions", exact=False)).to_be_visible()
    for page in finalists:
        expect(page.get_by_text("300", exact=True)).to_have_count(4)
    print("PASS: 8 entrants, 4 finalists, fresh scores, shared winners")
    browser.close()
