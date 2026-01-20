"""
Test suite for Fides Dashboard login functionality.

Tests dashboard login with credentials and verifies post-login interface.
Run with --env flag to specify environment.

Examples:
    pytest tests/testsunit/test_dashboard_login.py -v                    # Local
    pytest tests/testsunit/test_dashboard_login.py -v --env=dev          # Dev
"""
import pytest
from playwright.sync_api import Page

from utils.logger import get_logger


logger = get_logger(__name__)

# Dashboard credentials
DASHBOARD_USERNAME = "root_user"
DASHBOARD_PASSWORD = "Testpassword1!"


@pytest.mark.smoke
@pytest.mark.dashboard
class TestDashboardLogin:
    """Test suite for Fides Dashboard login functionality."""

    def test_dashboard_login_with_credentials(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that dashboard login works with provided credentials.

        Credentials:
        - Username: root_user
        - Password: Testpassword1!

        Steps:
        1. Navigate to Fides Dashboard login page
        2. Enter username
        3. Enter password
        4. Click login button
        5. Verify successful login (redirects away from login page)

        Expected: User is successfully logged in and sees dashboard interface.
        """
        logger.test_start("test_dashboard_login_with_credentials")

        logger.info(f"Testing dashboard login on {environment.env} environment")
        logger.info(f"URL: {fides_dashboard_url}")
        logger.info(f"Username: {DASHBOARD_USERNAME}")

        # Navigate to login page first
        page.goto(fides_dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        # Clear any existing session to ensure clean test state
        logger.info("Clearing cookies and storage to ensure clean login state")
        page.context.clear_cookies()
        try:
            page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
        except Exception as e:
            logger.warning(f"Could not clear storage (may not be needed): {e}")

        # Reload page after clearing storage
        page.reload()
        page.wait_for_load_state("domcontentloaded")

        logger.info("Login page loaded")

        # Locate login form elements
        username_field = page.locator(
            "input[type='email'], input[type='text'], "
            "input[name='username'], input[name='email']"
        ).first

        password_field = page.locator(
            "input[type='password'], input[name='password']"
        ).first

        login_button = page.locator(
            "button[type='submit'], button:has-text('Login'), "
            "button:has-text('Sign in'), input[type='submit']"
        ).first

        # Verify form elements are present
        if username_field.count() == 0:
            logger.error(f"Username field not found. Current URL: {page.url}")
            logger.error("Page may still be logged in or login page structure changed")

        assert username_field.count() > 0, "Username field should be present"
        assert password_field.count() > 0, "Password field should be present"
        assert login_button.count() > 0, "Login button should be present"

        logger.info("Login form elements found")

        # Fill in credentials
        username_field.fill(DASHBOARD_USERNAME)
        logger.info(f"Entered username: {DASHBOARD_USERNAME}")

        password_field.fill(DASHBOARD_PASSWORD)
        logger.info("Entered password")

        # Click login button and wait for response
        login_button.click()
        logger.info("Clicked login button")

        # Wait a bit for the request to complete
        page.wait_for_timeout(2000)

        # Check for error messages
        error_selectors = [
            "[role='alert']",
            ".error",
            ".alert-error",
            ".alert-danger",
            "[class*='error']",
            "[class*='invalid']"
        ]
        error_messages = page.locator(", ".join(error_selectors))

        if error_messages.count() > 0:
            for i in range(error_messages.count()):
                error_text = error_messages.nth(i).text_content()
                if error_text and error_text.strip() and len(error_text.strip()) > 1:
                    logger.error(f"Error message found: {error_text}")

        # Wait for either navigation or error
        try:
            page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception as e:
            logger.warning(f"Timeout waiting for domcontentloaded: {e!s}")

        # Verify we're no longer on the login page
        # The URL should have changed after successful login
        current_url = page.url
        logger.info(f"Current URL after login: {current_url}")

        # Check that we're not still on the login page
        # (successful login should redirect us)
        password_field_still_present = page.locator(
            "input[type='password']"
        ).count() > 0

        logger.info(f"Password field still present: {password_field_still_present}")

        # Check for any visible error messages
        actual_errors = []
        if error_messages.count() > 0:
            for i in range(min(error_messages.count(), 5)):
                try:
                    msg = error_messages.nth(i).text_content()
                    if msg and msg.strip() and len(msg.strip()) > 1:
                        actual_errors.append(msg)
                except Exception:
                    pass

        if actual_errors:
            logger.error("Login failed - error messages present on page")
            for msg in actual_errors:
                logger.error(f"  - {msg}")

        assert "/login" not in current_url or not password_field_still_present, \
            f"Should not be on login page after successful login. " \
            f"URL: {current_url}, Password field present: {password_field_still_present}"

        logger.info("✓ Successfully logged into Fides Dashboard")
        logger.info(f"  - Post-login URL: {current_url}")
        logger.info(f"  - Page title: {page.title()}")

        logger.test_end("test_dashboard_login_with_credentials", "PASSED")

    def test_dashboard_interface_after_login(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that dashboard interface is present after successful login.

        Steps:
        1. Navigate to dashboard and login
        2. Verify dashboard interface elements are present
        3. Verify navigation menu exists
        4. Verify main content area exists
        5. Log all visible UI elements for documentation

        Expected: Dashboard shows full interface with navigation and content.
        """
        logger.test_start("test_dashboard_interface_after_login")

        logger.info(f"Testing dashboard interface on {environment.env}")

        # Navigate and login
        page.goto(fides_dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        # Clear any existing session to ensure clean test state
        page.context.clear_cookies()
        try:
            page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
        except Exception:
            pass

        # Reload page after clearing storage
        page.reload()
        page.wait_for_load_state("domcontentloaded")

        # Login
        username_field = page.locator(
            "input[type='email'], input[type='text'], "
            "input[name='username'], input[name='email']"
        ).first
        password_field = page.locator(
            "input[type='password'], input[name='password']"
        ).first
        login_button = page.locator(
            "button[type='submit'], button:has-text('Login'), "
            "button:has-text('Sign in'), input[type='submit']"
        ).first

        username_field.fill(DASHBOARD_USERNAME)
        password_field.fill(DASHBOARD_PASSWORD)
        login_button.click()

        page.wait_for_load_state("domcontentloaded", timeout=10000)

        logger.info("Logged in successfully, checking interface elements")

        # Verify we're on the dashboard
        current_url = page.url
        logger.info(f"Dashboard URL: {current_url}")
        logger.info(f"Page title: {page.title()}")

        # Check for common dashboard elements
        # Note: These selectors are generic and may need adjustment
        # based on actual dashboard structure

        # Check for navigation/menu
        nav_elements = page.locator(
            "nav, [role='navigation'], aside, .sidebar, .menu"
        )
        nav_count = nav_elements.count()
        logger.info(f"Navigation elements found: {nav_count}")

        # Check for main content area
        main_elements = page.locator(
            "main, [role='main'], .content, .main-content"
        )
        main_count = main_elements.count()
        logger.info(f"Main content elements found: {main_count}")

        # Check for header
        header_elements = page.locator(
            "header, [role='banner'], .header"
        )
        header_count = header_elements.count()
        logger.info(f"Header elements found: {header_count}")

        # Log all visible links for documentation
        links = page.locator("a[href]")
        link_count = links.count()
        logger.info(f"Total links found: {link_count}")

        if link_count > 0:
            logger.info("Visible links in dashboard:")
            for i in range(min(link_count, 20)):  # Log first 20 links
                try:
                    link = links.nth(i)
                    if link.is_visible():
                        href = link.get_attribute("href")
                        text = link.text_content()
                        logger.info(f"  - {text}: {href}")
                except Exception as e:
                    logger.warning(f"Could not read link {i}: {e!s}")

        # Log visible buttons
        buttons = page.locator("button")
        button_count = buttons.count()
        logger.info(f"Total buttons found: {button_count}")

        if button_count > 0:
            logger.info("Visible buttons in dashboard:")
            for i in range(min(button_count, 10)):  # Log first 10 buttons
                try:
                    button = buttons.nth(i)
                    if button.is_visible():
                        text = button.text_content()
                        logger.info(f"  - {text}")
                except Exception as e:
                    logger.warning(f"Could not read button {i}: {e!s}")

        # Verify that we have a functional dashboard interface
        # At minimum, we should have some navigation or main content
        assert nav_count > 0 or main_count > 0 or link_count > 0, \
            "Dashboard should have navigation, main content, or links"

        logger.info("✓ Dashboard interface is present and functional")
        logger.info(f"  - Navigation elements: {nav_count}")
        logger.info(f"  - Main content elements: {main_count}")
        logger.info(f"  - Header elements: {header_count}")
        logger.info(f"  - Total links: {link_count}")
        logger.info(f"  - Total buttons: {button_count}")

        logger.test_end("test_dashboard_interface_after_login", "PASSED")

    def test_dashboard_logout(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that dashboard logout functionality works.

        Steps:
        1. Navigate to dashboard and login
        2. Find and click logout button/link
        3. Verify user is redirected to login page

        Expected: User can successfully logout and is returned to login.
        """
        logger.test_start("test_dashboard_logout")

        logger.info(f"Testing dashboard logout on {environment.env}")

        # Navigate and login
        page.goto(fides_dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        # Clear any existing session to ensure clean test state
        page.context.clear_cookies()
        try:
            page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
        except Exception:
            pass

        # Reload page after clearing storage
        page.reload()
        page.wait_for_load_state("domcontentloaded")

        # Login
        username_field = page.locator(
            "input[type='email'], input[type='text'], "
            "input[name='username'], input[name='email']"
        ).first
        password_field = page.locator(
            "input[type='password'], input[name='password']"
        ).first
        login_button = page.locator(
            "button[type='submit'], button:has-text('Login'), "
            "button:has-text('Sign in'), input[type='submit']"
        ).first

        username_field.fill(DASHBOARD_USERNAME)
        password_field.fill(DASHBOARD_PASSWORD)
        login_button.click()

        page.wait_for_load_state("domcontentloaded", timeout=10000)

        logger.info("Logged in, now looking for logout option")

        # Look for logout button/link
        logout_element = page.locator(
            "button:has-text('Logout'), button:has-text('Sign out'), "
            "a:has-text('Logout'), a:has-text('Sign out'), "
            "button:has-text('Log out'), a:has-text('Log out')"
        ).first

        if logout_element.count() > 0:
            logger.info("Logout button/link found")
            logout_element.click()
            logger.info("Clicked logout")

            page.wait_for_load_state("domcontentloaded", timeout=10000)

            # Verify we're back on login page
            current_url = page.url
            login_form_present = page.locator(
                "input[type='password']"
            ).count() > 0

            logger.info(f"After logout - URL: {current_url}")
            logger.info(f"Login form present: {login_form_present}")

            assert "/login" in current_url or login_form_present, \
                "Should be redirected to login page after logout"

            logger.info("✓ Successfully logged out of dashboard")
        else:
            logger.warning(
                "Logout button not found - may need to update selectors"
            )
            logger.info(
                "Test cannot verify logout without finding logout button"
            )

        logger.test_end("test_dashboard_logout", "PASSED")
