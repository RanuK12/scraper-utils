import pytest
from unittest.mock import patch, MagicMock
from src.static_scraper import StaticScraper


class TestStaticScraper:
    def test_initialization(self):
        scraper = StaticScraper(max_retries=2, timeout=15)
        assert scraper.timeout == 15
        assert scraper.retry_handler.max_retries == 2

    @patch("src.static_scraper.requests.Session")
    def test_fetch(self, mock_session_cls):
        mock_response = MagicMock()
        mock_response.text = "<html><title>Test</title></html>"
        mock_response.raise_for_status = MagicMock()

        mock_session = MagicMock()
        mock_session.get.return_value = mock_response
        mock_session_cls.return_value = mock_session

        scraper = StaticScraper(max_retries=1)
        result = scraper.fetch("http://example.com")

        assert result == "<html><title>Test</title></html>"
        mock_session.get.assert_called_once_with("http://example.com", timeout=10)

    def test_parse(self):
        html = '<html><head><title>Test</title></head><body><a href="/link">Link</a></body></html>'
        scraper = StaticScraper()
        result = scraper.parse(html)

        assert result["title"] == "Test"
        assert "/link" in result["links"]
