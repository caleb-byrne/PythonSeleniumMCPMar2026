"""
Book Store E2E Test
End-to-end test for the complete Book Store Application flow:
Login → Add Book → Verify in Profile → Delete Book → Logout
"""

import pytest
import allure
from pages.login_page import LoginPage
from pages.book_store_page import BookStorePage
from pages.book_detail_page import BookDetailPage
from pages.profile_page import ProfilePage
from utils.test_data_loader import get_test_data
from utils.logger import get_logger

logger = get_logger(__name__)


@allure.epic("Book Store Application")
@allure.feature("E2E User Flow")
@pytest.mark.bookstore
class TestBookStoreFlow:
    """End-to-end test for Book Store Application."""

    @pytest.fixture(autouse=True)
    def setup_test_data(self):
        """Load test data before each test."""
        self.test_data = get_test_data()
        self.username = self.test_data.get_username("valid_user")
        self.password = self.test_data.get_password("valid_user")
        logger.info(f"Test data loaded for user: {self.username}")

    @allure.story("Complete Book Store User Journey")
    @allure.title("User can login, add book, verify in profile, delete and logout")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_complete_book_store_flow(self, driver):
        """
        Test the complete user flow for Book Store Application.

        Steps:
        1. Navigate to login page and login with valid credentials
        2. Navigate to Book Store and click on a book
        3. Add the book to collection
        4. Navigate to Profile and verify book is in collection
        5. Delete the book from collection
        6. Verify book is removed
        7. Logout and verify on login page
        """
        # Initialize page objects
        login_page = LoginPage(driver)
        book_store_page = BookStorePage(driver)
        book_detail_page = BookDetailPage(driver)
        profile_page = ProfilePage(driver)

        # Step 1: Login
        with allure.step("Navigate to login page and login"):
            login_page.navigate_to_login()
            assert login_page.is_login_page_displayed(), "Login page not displayed"

            login_page.login(self.username, self.password)

        # Step 2: Navigate to Book Store and select a book
        with allure.step("Navigate to Book Store and select first book"):
            book_store_page.navigate_to_book_store()
            assert book_store_page.is_user_logged_in(), "User should be logged in"

            # Get available books and click the first one
            books = book_store_page.get_book_titles()
            assert len(books) > 0, "No books available in the store"

            book_title = books[0]
            allure.attach(book_title, name="Selected Book",
                          attachment_type=allure.attachment_type.TEXT)
            book_store_page.click_book_by_title(book_title)

        # Step 3: Add book to collection
        with allure.step("Add book to collection"):
            book_detail_page.wait_for_page_load()
            assert book_detail_page.is_book_detail_page_displayed(
            ), "Book detail page not displayed"

            # Verify we're on the correct book
            displayed_title = book_detail_page.get_title()
            assert displayed_title == book_title, f"Expected {book_title}, got {displayed_title}"

            # Add to collection
            alert_message = book_detail_page.add_book_to_collection()
            # Either "Book added to your collection." or "Book already present in the your collection!"
            assert "collection" in alert_message.lower(
            ), f"Unexpected alert: {alert_message}"
            allure.attach(alert_message, name="Add Book Alert",
                          attachment_type=allure.attachment_type.TEXT)

        # Step 4: Navigate to Profile and verify book
        with allure.step("Navigate to Profile and verify book is in collection"):
            profile_page.navigate_to_profile()
            profile_page.wait_for_page_load()
            assert profile_page.is_profile_page_displayed(), "Profile page not displayed"

            # Verify username
            username = profile_page.get_username()
            assert username == self.username, f"Expected username {self.username}, got {username}"

            # Verify book is in collection
            assert profile_page.is_book_in_collection(book_title), \
                f"Book '{book_title}' should be in collection"

            books_in_profile = profile_page.get_book_titles()
            allure.attach(
                "\n".join(books_in_profile),
                name="Books in Collection",
                attachment_type=allure.attachment_type.TEXT
            )

        # Step 5: Delete book from collection
        with allure.step("Delete book from collection"):
            profile_page.delete_book(book_title)

            # Wait a moment for the table to update
            profile_page.wait_for_page_load()

        # Step 6: Verify book is removed
        with allure.step("Verify book is removed from collection"):
            # Book should no longer be in collection
            assert not profile_page.is_book_in_collection(book_title), \
                f"Book '{book_title}' should be removed from collection"

        # Step 7: Logout
        with allure.step("Logout and verify on login page"):
            profile_page.click_logout()

            # Verify we're on login page
            assert login_page.is_login_page_displayed(), "Should be on login page after logout"

    @allure.story("Book Store Login")
    @allure.title("User can successfully login to Book Store")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_login_successful(self, driver):
        """Test that user can login successfully."""
        login_page = LoginPage(driver)
        book_store_page = BookStorePage(driver)

        with allure.step("Navigate to login page"):
            login_page.navigate_to_login()
            assert login_page.is_login_page_displayed()

        with allure.step("Login with valid credentials"):
            login_page.login(self.username, self.password)

        with allure.step("Verify user is logged in"):
            book_store_page.wait_for_page_load()
            assert book_store_page.is_user_logged_in(), "User should be logged in"

    @allure.story("Book Store Navigation")
    @allure.title("User can navigate to Book Store and view books")
    @allure.severity(allure.severity_level.NORMAL)
    def test_view_book_store(self, driver):
        """Test that user can view books in the store."""
        login_page = LoginPage(driver)
        book_store_page = BookStorePage(driver)

        # Login first
        login_page.navigate_to_login()
        login_page.login(self.username, self.password)

        with allure.step("Navigate to Book Store"):
            book_store_page.navigate_to_book_store()

        with allure.step("Verify books are displayed"):
            books = book_store_page.get_book_titles()
            assert len(books) > 0, "Books should be displayed"
            allure.attach(
                "\n".join(books),
                name="Available Books",
                attachment_type=allure.attachment_type.TEXT
            )

    @allure.story("Profile Management")
    @allure.title("User can view profile with collection")
    @allure.severity(allure.severity_level.NORMAL)
    def test_view_profile(self, driver):
        """Test that user can view their profile."""
        login_page = LoginPage(driver)
        profile_page = ProfilePage(driver)

        # Login first
        login_page.navigate_to_login()
        login_page.login(self.username, self.password)

        with allure.step("Navigate to Profile"):
            profile_page.navigate_to_profile()

        with allure.step("Verify profile is displayed"):
            assert profile_page.is_profile_page_displayed()
            username = profile_page.get_username()
            assert username == self.username

    @allure.story("Logout")
    @allure.title("User can logout from any page")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_logout_from_profile(self, driver):
        """Test that user can logout from profile page."""
        login_page = LoginPage(driver)
        profile_page = ProfilePage(driver)

        # Login first
        login_page.navigate_to_login()
        login_page.login(self.username, self.password)

        # Go to profile
        profile_page.navigate_to_profile()
        profile_page.wait_for_page_load()

        with allure.step("Click logout"):
            profile_page.click_logout()

        with allure.step("Verify on login page"):
            assert login_page.is_login_page_displayed()
