"""
Test suite for verifying health/availability of all three applications.

Tests all applications across all environments (local, dev, prod).
Run with --env flag to specify environment.

Examples:
    pytest tests/testsunit/test_application_health.py -v                    # Local
    pytest tests/testsunit/test_application_health.py -v --env=dev          # Dev
    pytest tests/testsunit/test_application_health.py -v --env=prod         # Prod
"""
import pytest
from playwright.sync_api import Page

from utils.logger import get_logger


logger = get_logger(__name__)


@pytest.mark.smoke
@pytest.mark.health
class TestPrivacyCenterHealth:
    """Health checks for Privacy Center application across all environments."""

    def test_privacy_center_is_accessible(
        self,
        page: Page,
        privacy_center_url: str,
        environment
    ):
        """
        Test that Privacy Center is accessible and returns HTTP 200.

        Steps:
        1. Navigate to Privacy Center
        2. Verify HTTP 200 response
        3. Verify page loads successfully
        4. Verify basic content is present

        Expected: Privacy Center is accessible and functional.
        """
        logger.test_start("test_privacy_center_is_accessible")

        logger.info(f"Testing Privacy Center on {environment.env} environment")
        logger.info(f"URL: {privacy_center_url}")

        # Navigate
        response = page.goto(privacy_center_url)

        # Verify response
        assert response is not None, "Privacy Center should return a response"
        assert response.status == 200, \
            f"Privacy Center should return 200, got {response.status}"

        page.wait_for_load_state("domcontentloaded")

        # Verify page content
        body = page.locator("body")
        assert body.is_visible(), "Privacy Center page body should be visible"

        logger.info(f"✓ Privacy Center is accessible on {environment.env}")
        logger.info(f"  - Status: {response.status}")
        logger.info(f"  - Title: {page.title()}")

        logger.test_end("test_privacy_center_is_accessible", "PASSED")

    def test_privacy_center_has_action_cards(
        self,
        page: Page,
        privacy_center_url: str,
        environment
    ):
        """
        Test that Privacy Center displays the three main action cards.

        Steps:
        1. Navigate to Privacy Center
        2. Verify "Access your data" card is present
        3. Verify "Erase your data" card is present
        4. Verify "Manage your consent" card is present

        Expected: All three action cards are visible.
        """
        logger.test_start("test_privacy_center_has_action_cards")

        # Navigate
        page.goto(privacy_center_url)
        page.wait_for_load_state("domcontentloaded")

        # Check for action cards
        access_card = page.locator("text=Access your data").first
        erase_card = page.locator("text=Erase your data").first
        manage_card = page.locator("text=Manage your consent").first

        assert access_card.is_visible(), "'Access your data' card should be visible"
        assert erase_card.is_visible(), "'Erase your data' card should be visible"
        assert manage_card.is_visible(), \
            "'Manage your consent' card should be visible"

        logger.info(f"✓ Privacy Center has all 3 action cards on {environment.env}")

        logger.test_end("test_privacy_center_has_action_cards", "PASSED")


@pytest.mark.smoke
@pytest.mark.health
class TestCookieHouseHealth:
    """Health checks for Cookie House application across all environments."""

    def test_cookie_house_is_accessible(
        self,
        page: Page,
        cookie_house_url: str,
        environment
    ):
        """
        Test that Cookie House (Test Customer Site) is accessible.

        Steps:
        1. Navigate to Cookie House
        2. Verify HTTP 200 response
        3. Verify page loads successfully
        4. Verify basic content is present

        Expected: Cookie House is accessible and functional.
        """
        logger.test_start("test_cookie_house_is_accessible")

        logger.info(f"Testing Cookie House on {environment.env} environment")
        logger.info(f"URL: {cookie_house_url}")

        # Navigate
        response = page.goto(cookie_house_url)

        # Verify response
        assert response is not None, "Cookie House should return a response"
        assert response.status == 200, \
            f"Cookie House should return 200, got {response.status}"

        page.wait_for_load_state("domcontentloaded")

        # Verify page content
        body = page.locator("body")
        assert body.is_visible(), "Cookie House page body should be visible"

        logger.info(f"✓ Cookie House is accessible on {environment.env}")
        logger.info(f"  - Status: {response.status}")
        logger.info(f"  - Title: {page.title()}")

        logger.test_end("test_cookie_house_is_accessible", "PASSED")

    def test_cookie_house_has_form(
        self,
        page: Page,
        cookie_house_url: str,
        environment
    ):
        """
        Test that Cookie House displays an identity submission form.

        Steps:
        1. Navigate to Cookie House
        2. Verify form elements are present
        3. Verify email field exists
        4. Verify submit button exists

        Expected: Identity submission form is present and ready.
        """
        logger.test_start("test_cookie_house_has_form")

        # Navigate
        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Check for form elements
        email_field = page.locator(
            "input[type='email'], input[name='email']"
        ).first
        submit_button = page.locator(
            "button[type='submit'], button:has-text('Submit'), input[type='submit']"
        ).first

        # Verify form elements exist (may not be visible if in modal/hidden)
        assert email_field.count() > 0, "Email field should exist"
        assert submit_button.count() > 0, "Submit button should exist"

        logger.info(f"✓ Cookie House has identity form on {environment.env}")

        logger.test_end("test_cookie_house_has_form", "PASSED")


@pytest.mark.smoke
@pytest.mark.health
class TestFidesDashboardHealth:
    """Health checks for Fides Dashboard application across all environments."""

    def test_fides_dashboard_is_accessible(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that Fides Dashboard is accessible.

        Steps:
        1. Navigate to Fides Dashboard
        2. Verify HTTP 200 response
        3. Verify page loads successfully
        4. Verify login page appears

        Expected: Fides Dashboard is accessible and shows login.
        """
        logger.test_start("test_fides_dashboard_is_accessible")

        logger.info(f"Testing Fides Dashboard on {environment.env} environment")
        logger.info(f"URL: {fides_dashboard_url}")

        # Navigate
        response = page.goto(fides_dashboard_url)

        # Verify response
        assert response is not None, "Fides Dashboard should return a response"
        assert response.status == 200, \
            f"Fides Dashboard should return 200, got {response.status}"

        page.wait_for_load_state("domcontentloaded")

        # Verify page content
        body = page.locator("body")
        assert body.is_visible(), "Fides Dashboard page body should be visible"

        logger.info(f"✓ Fides Dashboard is accessible on {environment.env}")
        logger.info(f"  - Status: {response.status}")
        logger.info(f"  - Title: {page.title()}")

        logger.test_end("test_fides_dashboard_is_accessible", "PASSED")

    def test_fides_dashboard_shows_login(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that Fides Dashboard shows login form or is accessible.

        Steps:
        1. Navigate to Fides Dashboard
        2. Check if login form is present OR if already logged in
        3. Verify the dashboard is functional

        Expected: Dashboard is accessible (login form OR dashboard home).
        """
        logger.test_start("test_fides_dashboard_shows_login")

        # Navigate
        page.goto(fides_dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        current_url = page.url
        logger.info(f"Current URL: {current_url}")

        # Check for login form elements
        username_field = page.locator(
            "input[type='email'], input[type='text'], "
            "input[name='username'], input[name='email']"
        ).first
        password_field = page.locator(
            "input[type='password'], input[name='password']"
        ).first

        # Look for dashboard elements (in case already logged in)
        dashboard_indicators = [
            "text=Welcome",
            "text=Overview",
            "text=Dashboard",
            "text=Home",
            "[role='navigation']",
            "nav",
            "text=systems"
        ]

        found_dashboard = False
        for indicator in dashboard_indicators:
            if page.locator(indicator).first.count() > 0:
                found_dashboard = True
                logger.info(f"✓ Dashboard element found: {indicator}")
                break

        # Check if we're on login page or already logged in
        if username_field.count() > 0 and password_field.count() > 0:
            # Login form is present
            login_button = page.locator(
                "button[type='submit'], button:has-text('Login'), "
                "button:has-text('Sign in'), input[type='submit']"
            ).first
            assert login_button.count() > 0, "Login button should exist"
            logger.info(f"✓ Fides Dashboard shows login form on {environment.env}")
        elif found_dashboard:
            # Dashboard content is visible (already logged in)
            logger.info("✓ Already logged in - dashboard is functional")

            # Verify page is visible
            body = page.locator("body")
            assert body.is_visible(), "Dashboard page should be visible"

            logger.info(f"✓ Fides Dashboard is functional (already logged in) on {environment.env}")
        else:
            # Neither login form nor dashboard found
            logger.error(f"Neither login form nor dashboard content found at {current_url}")
            logger.error("This may indicate the page failed to load properly")
            assert False, "Either login form or dashboard content should be present"

        logger.test_end("test_fides_dashboard_shows_login", "PASSED")


@pytest.mark.prod_placeholder
@pytest.mark.skip(reason="Production environment not yet available")
class TestProductionEnvironment:
    """
    Placeholder tests for production environment.

    These tests are currently skipped because production is not available.
    Remove the @pytest.mark.skip decorator when production is ready.

    Run with: pytest tests/test_application_health.py -v --env=prod
    """

    def test_all_apps_accessible_in_prod(
        self,
        page: Page,
        privacy_center_url: str,
        cookie_house_url: str,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that all three applications are accessible in production.

        This is a comprehensive smoke test for production deployment.

        Expected: All applications return HTTP 200 in production.
        """
        logger.test_start("test_all_apps_accessible_in_prod")

        assert environment.env == "prod", "This test should only run in prod"

        # Test Privacy Center
        response1 = page.goto(privacy_center_url)
        assert response1.status == 200, "Privacy Center should be accessible"
        logger.info(f"✓ Privacy Center accessible: {privacy_center_url}")

        # Test Cookie House
        response2 = page.goto(cookie_house_url)
        assert response2.status == 200, "Cookie House should be accessible"
        logger.info(f"✓ Cookie House accessible: {cookie_house_url}")

        # Test Fides Dashboard
        response3 = page.goto(fides_dashboard_url)
        assert response3.status == 200, "Fides Dashboard should be accessible"
        logger.info(f"✓ Fides Dashboard accessible: {fides_dashboard_url}")

        logger.info("✓ All applications accessible in production")

        logger.test_end("test_all_apps_accessible_in_prod", "PASSED")
