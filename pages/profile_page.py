"""
Profile Page
Page Object for demoqa.com/profile
"""

from typing import List

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

from pages.base_page import BasePage, Locator


class ProfilePage(BasePage):
    """Page Object for the Profile page."""

    # URL
    URL = "/profile"

    # Locators - captured from live DOM
    USERNAME_LABEL: Locator = (By.XPATH, "//*[text()='User Name :']")
    USERNAME_VALUE: Locator = (
        By.XPATH, "//*[text()='User Name :']/following-sibling::*[1]")
    LOGOUT_BUTTON: Locator = (By.XPATH, "//button[text()='Logout']")
    SEARCH_BOX: Locator = (By.ID, "searchBox")

    # Books table
    BOOKS_TABLE: Locator = (By.CSS_SELECTOR, ".rt-table")
    BOOK_ROWS: Locator = (By.CSS_SELECTOR, ".rt-tr-group")
    BOOK_TITLE_LINKS: Locator = (By.CSS_SELECTOR, ".mr-2 a")

    # Delete icons - in Action column
    DELETE_RECORD_ICONS: Locator = (By.CSS_SELECTOR, "[title='Delete']")

    # Action buttons
    GO_TO_STORE_BUTTON: Locator = (By.ID, "gotoStore")
    DELETE_ACCOUNT_BUTTON: Locator = (
        By.XPATH, "//button[text()='Delete Account']")
    DELETE_ALL_BOOKS_BUTTON: Locator = (
        By.XPATH, "//button[text()='Delete All Books']")

    # Delete confirmation modal
    DELETE_MODAL: Locator = (By.CSS_SELECTOR, ".modal-content")
    DELETE_MODAL_TITLE: Locator = (By.CSS_SELECTOR, ".modal-title")
    DELETE_MODAL_OK_BUTTON: Locator = (By.ID, "closeSmallModal-ok")
    DELETE_MODAL_CANCEL_BUTTON: Locator = (By.ID, "closeSmallModal-cancel")

    # Pagination
    PAGE_INFO: Locator = (By.CSS_SELECTOR, ".-pageInfo")
    PREVIOUS_BUTTON: Locator = (By.XPATH, "//button[text()='Previous']")
    NEXT_BUTTON: Locator = (By.XPATH, "//button[text()='Next']")

    # Loading
    LOADING_INDICATOR: Locator = (By.XPATH, "//*[text()='Loading...']")

    def __init__(self, driver: WebDriver):
        """Initialize ProfilePage."""
        super().__init__(driver)
        self.log.debug("ProfilePage initialized")

    def navigate_to_profile(self) -> "ProfilePage":
        """Navigate to the profile page."""
        base_url = self.config.get("base_url", "https://demoqa.com")
        url = f"{base_url}{self.URL}"
        self.log.info(f"Navigating to profile page: {url}")
        self.navigate_to(url)
        self.wait_for_page_load()
        return self

    def wait_for_page_load(self) -> "ProfilePage":
        """Wait for the profile page to fully load."""
        self.log.debug("Waiting for profile page to load")
        # Wait for loading indicator to disappear
        try:
            self.wait_for_element_invisible(self.LOADING_INDICATOR, timeout=5)
        except Exception:
            pass
        # Wait for table to be visible
        self.wait_for_element_visible(self.BOOKS_TABLE, timeout=10)
        self.log.debug("Profile page loaded")
        return self

    def get_username(self) -> str:
        """
        Get the logged in username.

        Returns:
            Username string
        """
        username = self.get_text(self.USERNAME_VALUE)
        self.log.debug(f"Got username: {username}")
        return username

    def get_book_titles(self) -> List[str]:
        """
        Get all book titles in the profile collection.

        Returns:
            List of book title strings
        """
        links = self.find_elements(self.BOOK_TITLE_LINKS)
        titles = [link.text for link in links if link.text]
        self.log.debug(f"Found {len(titles)} books in collection")
        return titles

    def get_book_count(self) -> int:
        """
        Get the number of books in the collection.

        Returns:
            Number of books
        """
        count = len(self.get_book_titles())
        self.log.debug(f"Book count: {count}")
        return count

    def is_book_in_collection(self, title: str) -> bool:
        """
        Check if a book is in the collection.

        Args:
            title: Book title to check

        Returns:
            True if book is in collection
        """
        book_locator: Locator = (By.LINK_TEXT, title)
        is_in_collection = self.is_displayed(book_locator)
        self.log.debug(f"Book '{title}' in collection: {is_in_collection}")
        return is_in_collection

    def click_delete_book(self, title: str) -> None:
        """
        Click the delete icon for a specific book.

        Args:
            title: Title of the book to delete
        """
        self.log.info(f"Clicking delete icon for book: '{title}'")
        # Find the row containing the book title
        row_locator: Locator = (
            By.XPATH, f"//a[text()='{title}']/ancestor::div[contains(@class, 'rt-tr')]//span[@title='Delete']")
        self.wait_for_element_clickable(row_locator)
        self.click(row_locator)

    def click_first_delete_icon(self) -> None:
        """Click the first delete icon in the table."""
        self.log.info("Clicking first delete icon")
        delete_icons = self.find_elements(self.DELETE_RECORD_ICONS)
        if delete_icons:
            delete_icons[0].click()
        else:
            self.log.error("No delete icons found")
            raise Exception("No delete icons found")

    def confirm_delete(self) -> None:
        """
        Confirm deletion in the modal dialog.

        This clicks OK and handles the success alert.
        """
        self.log.info("Confirming deletion in modal")
        self.wait_for_element_visible(self.DELETE_MODAL)
        self.click(self.DELETE_MODAL_OK_BUTTON)
        # Handle the JavaScript alert
        self.accept_alert()
        self.log.debug("Deletion confirmed")

    def cancel_delete(self) -> None:
        """Cancel deletion in the modal dialog."""
        self.log.info("Cancelling deletion in modal")
        self.wait_for_element_visible(self.DELETE_MODAL)
        self.click(self.DELETE_MODAL_CANCEL_BUTTON)

    def delete_book(self, title: str) -> None:
        """
        Delete a book from the collection.

        Args:
            title: Title of the book to delete
        """
        self.log.info(f"Deleting book: '{title}'")
        self.click_delete_book(title)
        self.confirm_delete()
        self.log.info(f"Book '{title}' deleted successfully")

    def delete_first_book(self) -> None:
        """Delete the first book in the collection."""
        self.log.info("Deleting first book in collection")
        self.click_first_delete_icon()
        self.confirm_delete()

    def delete_all_books(self) -> None:
        """Delete all books from the collection."""
        self.log.info("Deleting all books from collection")
        self.click(self.DELETE_ALL_BOOKS_BUTTON)
        # Handle confirmation if present
        try:
            self.confirm_delete()
        except Exception as e:
            self.log.debug(f"No confirmation needed or failed: {e}")

    def click_go_to_store(self) -> None:
        """Click the Go To Book Store button."""
        self.log.info("Clicking 'Go To Book Store' button")
        self.click(self.GO_TO_STORE_BUTTON)

    def click_logout(self) -> None:
        """Click the Logout button."""
        self.log.info("Clicking logout button")
        self.scroll_to_element(self.LOGOUT_BUTTON)
        self.click(self.LOGOUT_BUTTON)

    def is_collection_empty(self) -> bool:
        """
        Check if the book collection is empty.

        Returns:
            True if no books in collection
        """
        is_empty = self.get_book_count() == 0
        self.log.debug(f"Collection empty: {is_empty}")
        return is_empty

    def is_profile_page_displayed(self) -> bool:
        """
        Check if on the profile page.

        Returns:
            True if profile elements are visible
        """
        is_displayed = self.is_displayed(self.BOOKS_TABLE)
        self.log.debug(f"Profile page displayed: {is_displayed}")
        return is_displayed

    def is_delete_modal_displayed(self) -> bool:
        """
        Check if the delete confirmation modal is displayed.

        Returns:
            True if modal is visible
        """
        is_displayed = self.is_displayed(self.DELETE_MODAL)
        self.log.debug(f"Delete modal displayed: {is_displayed}")
        return is_displayed
