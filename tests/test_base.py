import pytest
from src.base_scraper import BaseScraper


class ConcreteScraper(BaseScraper):
    """Concrete implementation for testing."""

    def fetch(self, url: str):
        return f"content from {url}"

    def parse(self, content: str):
        return {"content": content}


class TestBaseScraper:
    def test_initialization(self):
        scraper = ConcreteScraper(max_retries=5, timeout=20)
        assert scraper.timeout == 20
        assert scraper.retry_handler.max_retries == 5

    def test_scrape_success(self):
        scraper = ConcreteScraper()
        result = scraper.scrape("http://example.com")
        assert result == {"content": "content from http://example.com"}

    def test_scrape_returns_none_on_none_content(self):
        class NoContentScraper(BaseScraper):
            def fetch(self, url):
                return None

            def parse(self, content):
                return {"content": content}

        scraper = NoContentScraper()
        result = scraper.scrape("http://example.com")
        assert result is None

    def test_scrape_returns_none_on_exception(self):
        class ErrorScraper(BaseScraper):
            def fetch(self, url):
                raise ConnectionError("Network error")

            def parse(self, content):
                return {}

        scraper = ErrorScraper(max_retries=1)
        result = scraper.scrape("http://example.com")
        assert result is None
