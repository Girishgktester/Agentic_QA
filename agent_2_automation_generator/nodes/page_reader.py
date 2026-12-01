from playwright.sync_api import sync_playwright
from ..graph.state import Agent2State
from agent_2_automation_generator.nodes.input_loader import load_test_cases


def read_page(state: Agent2State):
    print(f"Opening {state['app_url']} to read the real page elements")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(state["app_url"])
        snapshot = (
            f"Page title: {page.title()}\n" + page.locator("body").aria_snapshot()
        )
        browser.close()
    return {"page_snapshot": snapshot}