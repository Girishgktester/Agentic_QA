from unittest.mock import MagicMock

from agent_2_automation_generator.nodes.page_reader import read_page
# from agent_2_automation_generator.nodes.page_reader import read_page


def test_read_page(monkeypatch):

    mock_page = MagicMock()
    mock_page.title.return_value = "OrangeHRM"
    mock_page.locator.return_value.aria_snapshot.return_value = (
        "- heading 'Login'\n"
        "- textbox 'Username'\n"
        "- textbox 'Password'\n"
        "- button 'Login'"
    )

    mock_browser = MagicMock()
    mock_browser.new_page.return_value = mock_page

    mock_playwright = MagicMock()
    mock_playwright.chromium.launch.return_value = mock_browser

    mock_sync_playwright = MagicMock()
    mock_sync_playwright.return_value.__enter__.return_value = mock_playwright

    monkeypatch.setattr(
        "agent_2_automation_generator.nodes.page_reader.sync_playwright",
        mock_sync_playwright
    )

    state = {
        "app_url": "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
    }

    result = read_page(state)

    assert "Page title: OrangeHRM" in result["page_snapshot"]
    assert "heading 'Login'" in result["page_snapshot"]
    assert "textbox 'Username'" in result["page_snapshot"]
    assert "textbox 'Password'" in result["page_snapshot"]

    mock_playwright.chromium.launch.assert_called_once_with(headless=False)
    mock_page.goto.assert_called_once_with(state["app_url"])
    mock_browser.close.assert_called_once()