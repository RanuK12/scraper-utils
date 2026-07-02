from typing import Optional
import requests
from bs4 import BeautifulSoup
from loguru import logger
from src.base_scraper import BaseScraper


class StaticScraper(BaseScraper):
    """Scraper for static websites using requests and BeautifulSoup."""

    def __init__(self, max_retries: int = 3, timeout: int = 10):
        super().__init__(max_retries=max_retries, timeout=timeout)
        self.session = requests.Session()

    def fetch(self, url: str) -> Optional[str]:
        """Fetch static HTML content from a URL."""
        def _do_fetch():
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.text

        return self.retry_handler.execute(_do_fetch)

    def parse(self, content: str) -> dict:
        """Parse HTML content using BeautifulSoup."""
        soup = BeautifulSoup(content, "html.parser")
        return {
            "title": soup.title.string if soup.title else None,
            "text": soup.get_text(strip=True),
            "links": [a.get("href") for a in soup.find_all("a", href=True)],
        }
