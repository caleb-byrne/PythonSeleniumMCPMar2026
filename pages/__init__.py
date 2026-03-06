# Page Objects Module
from pages.base_page import BasePage
from pages.login_page import LoginPage
from pages.book_store_page import BookStorePage
from pages.book_detail_page import BookDetailPage
from pages.profile_page import ProfilePage

__all__ = [
    "BasePage",
    "LoginPage",
    "BookStorePage",
    "BookDetailPage",
    "ProfilePage",
]
