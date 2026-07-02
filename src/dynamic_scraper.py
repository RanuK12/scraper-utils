from typing import Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from loguru import logger
from src.base_scraper import BaseScraper


class DynamicScraper(BaseScraper):
    """Scraper for JavaScript-rendered websites using Selenium."""

    def __init__(self, max_retries: int = 3, timeout: int = 10, headless: bool = True):
        super().__init__(max_retries=max_retries, timeout=timeout)
        self.headless = headless
        self.driver = None

    def _get_driver(self) -> webdriver.Chrome:
        """Create and return a Chrome WebDriver instance."""
        options = Options()
        if self.headless:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        return webdriver.Chrome(options=options)

    def fetch(self, url: str) -> Optional[str]:
        """Fetch JavaScript-rendered content from a URL."""
        def _do_fetch():
            self.driver = self._get_driver()
            self.driver.get(url)
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located(("tag name", "body"))
            )
            return self.driver.page_source

        try:
            return self.retry_handler.execute(_do_fetch)
        except TimeoutException:
            logger.error(f"Timeout waiting for page to load: {url}")
            return None
        finally:
            self.close()

    def parse(self, content: str) -> dict:
        """Parse page source content."""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(content, "html.parser")
        return {
            "title": soup.title.string if soup.title else None,
            "text": soup.get_text(strip=True),
        }

    def close(self):
        """Close the WebDriver if it exists."""
        if self.driver:
            self.driver.quit()
            self.driver = None
            logger.debug("WebDriver closed")

    def __del__(self):
        self.close()
