"""
Book Store Page
Page Object for demoqa.com/books
"""

from typing import List

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

from pages.base_page import BasePage, Locator


class BookStorePage(BasePage):
    """Page Object for the Book Store page."""

    # URL
    URL = "/books"

    # Locators - captured from live DOM
    SEARCH_BOX: Locator = (By.ID, "searchBox")
    LOGOUT_BUTTON: Locator = (By.ID, "submit")
    USERNAME_VALUE: Locator = (By.ID, "userName-value")

    # Table locators
    BOOKS_TABLE: Locator = (By.CSS_SELECTOR, ".rt-table")
    BOOK_ROWS: Locator = (By.CSS_SELECTOR, ".rt-tr-group")
    BOOK_TITLE_LINKS: Locator = (By.CSS_SELECTOR, ".mr-2 a")

    # Specific book link (dynamic - use get_book_link_locator method)
    LOADING_INDICATOR: Locator = (By.XPATH, "//*[text()='Loading...']")

    def __init__(self, driver: WebDriver):
        """Initialize BookStorePage."""
        super().__init__(driver)
        self.log.debug("BookStorePage initialized")

    def navigate_to_book_store(self) -> "BookStorePage":
        """Navigate to the book store page."""
        base_url = self.config.get("base_url", "https://demoqa.com")
        url = f"{base_url}{self.URL}"
        self.log.info(f"Navigating to book store: {url}")
        self.navigate_to(url)
        self.wait_for_page_load()
        return self

    def wait_for_page_load(self) -> "BookStorePage":
        """Wait for the page to fully load."""
        self.log.debug("Waiting for book store page to load")
        # Wait for loading indicator to disappear
        try:
            self.wait_for_element_invisible(self.LOADING_INDICATOR, timeout=5)
        except Exception:
            pass  # Loading may have already completed
        # Wait for table to be visible
        self.wait_for_element_visible(self.BOOKS_TABLE)
        self.log.debug("Book store page loaded")
        return self

    def search_book(self, search_term: str) -> "BookStorePage":
        """
        Search for a book.

        Args:
            search_term: Term to search for
        """
        self.log.info(f"Searching for book: '{search_term}'")
        self.wait_for_element_visible(self.SEARCH_BOX)
        self.type_text(self.SEARCH_BOX, search_term)
        return self

    def clear_search(self) -> "BookStorePage":
        """Clear the search box."""
        self.log.debug("Clearing search box")
        self.clear(self.SEARCH_BOX)
        return self

    def get_book_titles(self) -> List[str]:
        """
        Get all visible book titles.

        Returns:
            List of book title strings
        """
        self.wait_for_page_load()
        links = self.find_elements(self.BOOK_TITLE_LINKS)
        titles = [link.text for link in links if link.text]
        self.log.debug(f"Found {len(titles)} book titles")
        return titles

    def click_book_by_title(self, title: str) -> None:
        """
        Click on a book by its title.

        Args:
            title: Title of the book to click
        """
        self.log.info(f"Clicking on book: '{title}'")
        book_locator: Locator = (By.LINK_TEXT, title)
        self.wait_for_element_clickable(book_locator)
        self.click(book_locator)

    def click_first_book(self) -> str:
        """
        Click on the first book in the list.

        Returns:
            Title of the clicked book
        """
        self.log.info("Clicking first book in list")
        self.wait_for_page_load()
        links = self.find_elements(self.BOOK_TITLE_LINKS)
        if links:
            title = links[0].text
            self.log.debug(f"First book title: '{title}'")
            links[0].click()
            return title
        self.log.error("No books found in the book store")
        raise Exception("No books found in the book store")

    def is_book_displayed(self, title: str) -> bool:
        """
        Check if a book with the given title is displayed.

        Args:
            title: Title to check for

        Returns:
            True if book is displayed
        """
        book_locator: Locator = (By.LINK_TEXT, title)
        is_displayed = self.is_displayed(book_locator)
        self.log.debug(f"Book '{title}' displayed: {is_displayed}")
        return is_displayed

    def get_logged_in_username(self) -> str:
        """
        Get the logged in username.

        Returns:
            Username of logged in user
        """
        username = self.get_text(self.USERNAME_VALUE)
        self.log.debug(f"Logged in username: {username}")
        return username

    def click_logout(self) -> None:
        """Click the Logout button."""
        self.log.info("Clicking logout button")
        self.click(self.LOGOUT_BUTTON)

    def is_user_logged_in(self) -> bool:
        """
        Check if a user is logged in.

        Returns:
            True if logout button is visible
        """
        is_logged_in = self.is_displayed(self.LOGOUT_BUTTON)
        self.log.debug(f"User logged in: {is_logged_in}")
        return is_logged_in
