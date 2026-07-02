import pytest
from unittest.mock import patch, MagicMock
from src.dynamic_scraper import DynamicScraper


class TestDynamicScraper:
    def test_initialization(self):
        scraper = DynamicScraper(max_retries=2, timeout=15, headless=False)
        assert scraper.timeout == 15
        assert scraper.headless is False

    @patch("src.dynamic_scraper.webdriver.Chrome")
    def test_fetch(self, mock_chrome_cls):
        mock_driver = MagicMock()
        mock_driver.page_source = "<html><title>Dynamic</title></html>"
        mock_chrome_cls.return_value = mock_driver

        scraper = DynamicScraper(max_retries=1, headless=True)
        result = scraper.fetch("http://example.com")

        assert result == "<html><title>Dynamic</title></html>"
        mock_driver.get.assert_called_once_with("http://example.com")
        mock_driver.quit.assert_called_once()

    def test_parse(self):
        html = "<html><head><title>Dynamic Page</title></head><body>Content</body></html>"
        scraper = DynamicScraper()
        result = scraper.parse(html)

        assert result["title"] == "Dynamic Page"
        assert "Content" in result["text"]

    def test_close_when_no_driver(self):
        scraper = DynamicScraper()
        scraper.close()  # Should not raise
        assert scraper.driver is None
