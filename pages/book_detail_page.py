"""
Book Detail Page
Page Object for demoqa.com/books?search={ISBN}
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class BookDetailPage(BasePage):
    """Page Object for the Book Detail page."""

    # Locators - captured from live DOM
    # Note: Both 'Back To Book Store' and 'Add To Your Collection' share
    # the same ID but have different button text
    BACK_TO_STORE_BUTTON: Locator = (
        By.XPATH, "//button[text()='Back To Book Store']")
    ADD_TO_COLLECTION_BUTTON: Locator = (
        By.XPATH, "//button[text()='Add To Your Collection']")
    LOGOUT_BUTTON: Locator = (By.ID, "submit")

    # Book details - wrapper elements contain label and value
    ISBN_WRAPPER: Locator = (By.ID, "ISBN-wrapper")
    TITLE_WRAPPER: Locator = (By.ID, "title-wrapper")
    SUBTITLE_WRAPPER: Locator = (By.ID, "subtitle-wrapper")
    AUTHOR_WRAPPER: Locator = (By.ID, "author-wrapper")
    PUBLISHER_WRAPPER: Locator = (By.ID, "publisher-wrapper")
    TOTAL_PAGES_WRAPPER: Locator = (By.ID, "pages-wrapper")
    DESCRIPTION_WRAPPER: Locator = (By.ID, "description-wrapper")
    WEBSITE_WRAPPER: Locator = (By.ID, "website-wrapper")

    # Value selectors within wrappers
    ISBN_VALUE: Locator = (By.CSS_SELECTOR, "#ISBN-wrapper #userName-value")
    TITLE_VALUE: Locator = (By.CSS_SELECTOR, "#title-wrapper #userName-value")
    AUTHOR_VALUE: Locator = (
        By.CSS_SELECTOR, "#author-wrapper #userName-value")
    PUBLISHER_VALUE: Locator = (
        By.CSS_SELECTOR, "#publisher-wrapper #userName-value")

    # Heading
    BOOK_STORE_HEADING: Locator = (By.XPATH, "//h1[text()='Book Store']")

    def __init__(self, driver: WebDriver):
        """Initialize BookDetailPage."""
        super().__init__(driver)
        self.log.debug("BookDetailPage initialized")

    def wait_for_page_load(self) -> "BookDetailPage":
        """Wait for the book detail page to load."""
        self.log.debug("Waiting for book detail page to load")
        self.wait_for_element_visible(self.BOOK_STORE_HEADING)
        self.log.debug("Book detail page loaded")
        return self

    def get_isbn(self) -> str:
        """
        Get the book's ISBN.

        Returns:
            ISBN string
        """
        isbn = self.get_text(self.ISBN_VALUE)
        self.log.debug(f"Book ISBN: {isbn}")
        return isbn

    def get_title(self) -> str:
        """
        Get the book's title.

        Returns:
            Title string
        """
        title = self.get_text(self.TITLE_VALUE)
        self.log.debug(f"Book title: {title}")
        return title

    def get_author(self) -> str:
        """
        Get the book's author.

        Returns:
            Author string
        """
        author = self.get_text(self.AUTHOR_VALUE)
        self.log.debug(f"Book author: {author}")
        return author

    def get_publisher(self) -> str:
        """
        Get the book's publisher.

        Returns:
            Publisher string
        """
        publisher = self.get_text(self.PUBLISHER_VALUE)
        self.log.debug(f"Book publisher: {publisher}")
        return publisher

    def click_add_to_collection(self) -> None:
        """
        Click the 'Add To Your Collection' button.

        Note: This will trigger a JavaScript alert on success or if book
        is already in collection.
        """
        self.log.info("Clicking 'Add To Your Collection' button")
        self.scroll_to_element(self.ADD_TO_COLLECTION_BUTTON)
        self.click(self.ADD_TO_COLLECTION_BUTTON)

    def add_book_to_collection(self) -> str:
        """
        Add the current book to collection and handle the alert.

        Returns:
            Alert message text ('Book added to your collection.' or 
            'Book already present in the your collection!')
        """
        self.log.info("Adding book to collection")
        self.click_add_to_collection()
        alert_text = self.get_alert_text()
        self.accept_alert()
        self.log.info(f"Add to collection result: {alert_text}")
        return alert_text

    def click_back_to_store(self) -> None:
        """Click the 'Back To Book Store' button."""
        self.log.info("Clicking 'Back To Book Store' button")
        self.click(self.BACK_TO_STORE_BUTTON)

    def click_logout(self) -> None:
        """Click the Logout button."""
        self.log.info("Clicking logout button")
        self.click(self.LOGOUT_BUTTON)

    def is_add_button_displayed(self) -> bool:
        """
        Check if the Add To Your Collection button is displayed.

        Returns:
            True if button is displayed
        """
        is_displayed = self.is_displayed(self.ADD_TO_COLLECTION_BUTTON)
        self.log.debug(f"Add button displayed: {is_displayed}")
        return is_displayed

    def is_book_detail_page_displayed(self) -> bool:
        """
        Check if on book detail page.

        Returns:
            True if book detail elements are visible
        """
        is_displayed = self.is_displayed(self.ISBN_WRAPPER)
        self.log.debug(f"Book detail page displayed: {is_displayed}")
        return is_displayed
