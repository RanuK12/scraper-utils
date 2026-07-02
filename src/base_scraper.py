from abc import ABC, abstractmethod
from typing import Optional
from loguru import logger
from src.utils import RetryHandler


class BaseScraper(ABC):
    """Base class for all scrapers with common functionality."""

    def __init__(self, max_retries: int = 3, timeout: int = 10):
        self.timeout = timeout
        self.retry_handler = RetryHandler(max_retries=max_retries)
        logger.info(f"Initialized {self.__class__.__name__}")

    @abstractmethod
    def fetch(self, url: str) -> Optional[str]:
        """Fetch content from a URL."""
        pass

    @abstractmethod
    def parse(self, content: str) -> dict:
        """Parse the fetched content."""
        pass

    def scrape(self, url: str) -> Optional[dict]:
        """Main method to fetch and parse content with error handling."""
        try:
            logger.info(f"Scraping: {url}")
            content = self.fetch(url)
            if content is None:
                logger.warning(f"No content fetched from {url}")
                return None
            result = self.parse(content)
            logger.info(f"Successfully scraped {url}")
            return result
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None
