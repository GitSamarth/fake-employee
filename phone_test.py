"""Optional browser smoke test. Start both servers before running."""
from playwright.sync_api import sync_playwright, expect
import os

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    pages = []
    for index, name in enumerate(["Samarth", "Priya", "Aman", "Neha"]):
        page = browser.new_page(viewport={"width": 320 + index*32, "height": 740},
                                is_mobile=True, has_touch=True)
        pages.append(page)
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
    page.reload()
    expect(page.locator("li")).to_have_count(4)
    expect(page.get_by_text("Neha", exact=True).locator("..")).to_contain_text("(you)")
    pages[0].get_by_text("Leave room").tap()
    expect(page.get_by_text("Priya", exact=True).locator("..")).to_contain_text("Host")
    expect(page.get_by_role("status")).to_contain_text("Waiting for 1 more")
    for other in pages[1:]:
        other.get_by_text("Leave room").tap()
        expect(other.locator(".primary")).to_be_visible()
    print("PASS: four sessions, readiness, reload, host transfer")
    browser.close()
