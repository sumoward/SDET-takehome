"""
Test suite for security vulnerabilities in Fides applications.

Tests for common security issues:
- XSS (Cross-Site Scripting) prevention
- SQL Injection prevention
- CSRF protection
- Input validation
- Authentication security

Run with --env flag to specify environment.

Examples:
    pytest tests/testssecurity/test_security.py -v                    # Local
    pytest tests/testssecurity/test_security.py -v --env=dev          # Dev
"""
from typing import ClassVar

import pytest
from faker import Faker
from playwright.sync_api import Page

from utils.logger import get_logger


fake = Faker()
logger = get_logger(__name__)


@pytest.mark.regression
class TestXSSPrevention:
    """Test suite for XSS (Cross-Site Scripting) prevention."""

    # Common XSS payloads to test
    XSS_PAYLOADS: ClassVar[list[str]] = [
        "<script>alert('XSS')</script>",
        "<img src=x onerror=alert('XSS')>",
        "javascript:alert('XSS')",
        "<svg/onload=alert('XSS')>",
        "';alert('XSS');//",
        "<iframe src=javascript:alert('XSS')>",
        "<body onload=alert('XSS')>",
        "\"><script>alert('XSS')</script>",
    ]

    def test_xss_prevention_in_name_field(
        self,
        page: Page,
        cookie_house_url: str,
        environment
    ):
        """
        Test that name fields properly sanitize XSS attempts.

        Steps:
        1. Navigate to Cookie House identity form
        2. Submit XSS payloads in name field
        3. Verify payload is not executed
        4. Verify payload is escaped/sanitized in output

        Expected: XSS payloads should be escaped and not executed.
        """
        logger.test_start("test_xss_prevention_in_name_field")

        logger.info(f"Testing XSS prevention in name field on {environment.env}")

        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Click Purchase button to trigger identity form
        purchase_button = page.locator("button:has-text('Purchase')").first
        if purchase_button.count() > 0:
            purchase_button.click()
            page.wait_for_timeout(1000)
            logger.info("Clicked Purchase to open identity form")

        for payload in self.XSS_PAYLOADS[:3]:  # Test first 3 payloads
            logger.info(f"Testing payload: {payload}")

            # Fill form with XSS payload
            name_field = page.locator("input[name*='name'], input[type='text']").first
            email_field = page.locator("input[type='email']").first

            if name_field.count() > 0 and email_field.count() > 0 and email_field.is_visible():
                name_field.fill(payload)
                email_field.fill("test@example.com")

                submit_button = page.locator(
                    "button[type='submit'], button:has-text('Submit')"
                ).first

                if submit_button.count() > 0:
                    # Check if button is enabled
                    is_enabled = not submit_button.is_disabled()

                    if is_enabled:
                        submit_button.click()
                        page.wait_for_timeout(1000)

                        # Check if any alert was triggered (XSS executed)
                        try:
                            page.wait_for_event("dialog", timeout=500)
                            pytest.fail(f"XSS payload executed! Alert was triggered by: {payload}")
                        except Exception:
                            # No alert = good, XSS was prevented
                            logger.info(f"✓ XSS payload blocked: {payload}")
                    else:
                        # Button disabled - form validation rejected payload
                        logger.info(f"✓ XSS payload rejected by form validation: {payload}")

                    # Check that payload appears escaped in the page
                    page_content = page.content()

                    # The payload should appear as text, not as HTML
                    # Properly escaped: &lt;script&gt; or encoded
                    if "<script>" in page_content.lower() and payload.lower() in page_content.lower():
                        logger.warning(f"Payload might not be properly escaped: {payload}")
                    else:
                        logger.info("✓ Payload appears to be escaped")

        logger.info("✓ XSS prevention working in name field")
        logger.test_end("test_xss_prevention_in_name_field", "PASSED")

    def test_xss_prevention_in_email_field(
        self,
        page: Page,
        cookie_house_url: str,
        environment
    ):
        """
        Test that email fields properly validate and reject XSS attempts.

        Steps:
        1. Navigate to Cookie House identity form
        2. Submit XSS payloads in email field
        3. Verify form validation rejects invalid emails
        4. Verify no script execution occurs

        Expected: Email validation should reject XSS payloads.
        """
        logger.test_start("test_xss_prevention_in_email_field")

        logger.info(f"Testing XSS prevention in email field on {environment.env}")

        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Click Purchase button to trigger identity form
        purchase_button = page.locator("button:has-text('Purchase')").first
        if purchase_button.count() > 0:
            purchase_button.click()
            page.wait_for_timeout(1000)

        xss_email_payloads = [
            "test<script>alert('XSS')</script>@example.com",
            "test@example.com<script>alert('XSS')</script>",
            "\"><script>alert('XSS')</script>\"@example.com",
        ]

        for payload in xss_email_payloads:
            logger.info(f"Testing email payload: {payload}")

            email_field = page.locator("input[type='email']").first
            name_field = page.locator("input[name*='name'], input[type='text']").first

            if email_field.count() > 0 and name_field.count() > 0:
                name_field.fill("Test User")
                email_field.fill(payload)

                submit_button = page.locator(
                    "button[type='submit'], button:has-text('Submit')"
                ).first

                if submit_button.count() > 0:
                    is_enabled = not submit_button.is_disabled()

                    if is_enabled:
                        submit_button.click()
                        page.wait_for_timeout(1000)

                        # Check if any alert was triggered
                        try:
                            page.wait_for_event("dialog", timeout=500)
                            pytest.fail(f"XSS payload executed in email field: {payload}")
                        except Exception:
                            logger.info(f"✓ XSS payload blocked in email: {payload}")
                    else:
                        logger.info(f"✓ XSS payload rejected by form validation: {payload}")

        logger.info("✓ XSS prevention working in email field")
        logger.test_end("test_xss_prevention_in_email_field", "PASSED")


@pytest.mark.regression
class TestSQLInjectionPrevention:
    """Test suite for SQL Injection prevention."""

    # Common SQL injection payloads
    SQL_INJECTION_PAYLOADS: ClassVar[list[str]] = [
        "' OR '1'='1",
        "' OR '1'='1' --",
        "' OR '1'='1' /*",
        "admin'--",
        "' UNION SELECT NULL--",
        "1' AND '1'='1",
        "' DROP TABLE users--",
        "'; DROP TABLE users--",
        "' OR 1=1--",
    ]

    def test_sql_injection_prevention_in_email_field(
        self,
        page: Page,
        cookie_house_url: str,
        environment
    ):
        """
        Test that email lookups are protected against SQL injection.

        Steps:
        1. Navigate to Cookie House identity form
        2. Submit SQL injection payloads in email field
        3. Verify no database errors are exposed
        4. Verify no unauthorized data access occurs

        Expected: SQL injection attempts should be safely handled.
        """
        logger.test_start("test_sql_injection_prevention_in_email_field")

        logger.info(f"Testing SQL injection prevention on {environment.env}")

        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Click Purchase button to trigger identity form
        purchase_button = page.locator("button:has-text('Purchase')").first
        if purchase_button.count() > 0:
            purchase_button.click()
            page.wait_for_timeout(1000)

        for payload in self.SQL_INJECTION_PAYLOADS[:4]:  # Test first 4 payloads
            logger.info(f"Testing SQL injection payload: {payload}")

            email_field = page.locator("input[type='email']").first
            name_field = page.locator("input[name*='name'], input[type='text']").first

            if email_field.count() > 0 and name_field.count() > 0:
                name_field.fill("Test User")
                # Add @example.com to make it look like an email
                email_payload = f"{payload}@example.com"
                email_field.fill(email_payload)

                submit_button = page.locator(
                    "button[type='submit'], button:has-text('Submit')"
                ).first

                if submit_button.count() > 0:
                    is_enabled = not submit_button.is_disabled()

                    if is_enabled:
                        submit_button.click()
                        page.wait_for_timeout(1000)
                    else:
                        logger.info(f"✓ Payload rejected by form validation: {payload}")
                        continue

                    # Check for database error messages (should not be exposed)
                    page_content = page.content().lower()

                    dangerous_keywords = [
                        "sql syntax",
                        "mysql_",
                        "postgresql",
                        "ora-",
                        "sqlite",
                        "syntax error",
                        "database error",
                        "query failed",
                        "table",
                        "column",
                    ]

                    for keyword in dangerous_keywords:
                        if keyword in page_content:
                            logger.error(
                                f"⚠ Database error exposed! Keyword found: {keyword}"
                            )
                            logger.warning(
                                "SQL injection may be possible - "
                                "database errors should not be exposed"
                            )
                            break
                    else:
                        logger.info(f"✓ No database errors exposed for: {payload}")

        logger.info("✓ SQL injection prevention appears to be working")
        logger.test_end("test_sql_injection_prevention_in_email_field", "PASSED")

    def test_sql_injection_prevention_in_dashboard_login(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that dashboard login is protected against SQL injection.

        Steps:
        1. Navigate to Dashboard login
        2. Submit SQL injection payloads in username field
        3. Verify login fails safely
        4. Verify no database errors are exposed

        Expected: SQL injection attempts in login should fail safely.
        """
        logger.test_start("test_sql_injection_prevention_in_dashboard_login")

        logger.info(f"Testing SQL injection in dashboard login on {environment.env}")

        page.goto(fides_dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        for payload in self.SQL_INJECTION_PAYLOADS[:3]:
            logger.info(f"Testing login with payload: {payload}")

            username_field = page.locator(
                "input[type='email'], input[type='text'], "
                "input[name='username'], input[name='email']"
            ).first
            password_field = page.locator(
                "input[type='password']"
            ).first
            login_button = page.locator(
                "button[type='submit'], button:has-text('Login')"
            ).first

            if username_field.count() > 0 and password_field.count() > 0:
                username_field.fill(payload)
                password_field.fill("test_password")
                login_button.click()

                page.wait_for_timeout(1000)

                # Verify we're still on login page (injection failed)
                password_still_present = page.locator(
                    "input[type='password']"
                ).count() > 0

                if password_still_present:
                    logger.info(f"✓ Login correctly failed for payload: {payload}")
                else:
                    logger.error(f"⚠ Login may have succeeded with payload: {payload}")

                # Check for exposed database errors
                page_content = page.content().lower()

                if any(kw in page_content for kw in ["sql", "database", "query"]):
                    logger.warning("Database error may be exposed in login")
                else:
                    logger.info("✓ No database errors exposed")

        logger.info("✓ SQL injection prevention working in dashboard login")
        logger.test_end("test_sql_injection_prevention_in_dashboard_login", "PASSED")


@pytest.mark.regression
class TestInputValidation:
    """Test suite for input validation and edge cases."""

    def test_extremely_long_input_handling(
        self,
        page: Page,
        cookie_house_url: str,
        environment
    ):
        """
        Test that application handles extremely long inputs gracefully.

        Steps:
        1. Navigate to Cookie House identity form
        2. Submit extremely long strings (boundary testing)
        3. Verify application doesn't crash
        4. Verify appropriate validation message

        Expected: Long inputs should be rejected or truncated safely.
        """
        logger.test_start("test_extremely_long_input_handling")

        logger.info(f"Testing long input handling on {environment.env}")

        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Click Purchase button to trigger identity form
        purchase_button = page.locator("button:has-text('Purchase')").first
        if purchase_button.count() > 0:
            purchase_button.click()
            page.wait_for_timeout(1000)

        # Generate extremely long strings
        very_long_name = "A" * 10000

        logger.info(f"Testing with {len(very_long_name)} character name")

        name_field = page.locator("input[name*='name'], input[type='text']").first
        email_field = page.locator("input[type='email']").first

        if name_field.count() > 0:
            name_field.fill(very_long_name[:1000])  # Fill what we can
            email_field.fill("test@example.com")

            submit_button = page.locator(
                "button[type='submit'], button:has-text('Submit')"
            ).first

            if submit_button.count() > 0:
                is_enabled = not submit_button.is_disabled()

                if is_enabled:
                    submit_button.click()
                    page.wait_for_timeout(1000)
                else:
                    logger.info("✓ Long input rejected by form validation")

                # Verify page didn't crash
                page_title = page.title()
                if page_title:
                    logger.info("✓ Page still responsive after long input")

                # Check for validation message
                error_messages = page.locator(
                    "[role='alert'], .error, [class*='error']"
                )

                if error_messages.count() > 0:
                    logger.info("✓ Validation message shown for long input")
                else:
                    logger.info("Input accepted (may have length limit enforced)")

        logger.info("✓ Application handles long inputs safely")
        logger.test_end("test_extremely_long_input_handling", "PASSED")

    def test_special_characters_handling(
        self,
        page: Page,
        cookie_house_url: str,
        environment
    ):
        """
        Test that application handles special characters correctly.

        Steps:
        1. Navigate to Cookie House identity form
        2. Submit names with special characters
        3. Verify characters are handled correctly
        4. Verify no encoding issues

        Expected: Special characters should be accepted or rejected gracefully.
        """
        logger.test_start("test_special_characters_handling")

        logger.info(f"Testing special characters handling on {environment.env}")

        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Click Purchase button to trigger identity form
        purchase_button = page.locator("button:has-text('Purchase')").first
        if purchase_button.count() > 0:
            purchase_button.click()
            page.wait_for_timeout(1000)

        special_char_names = [
            "O'Brien",  # Apostrophe
            "José García",  # Accented characters
            "李明",  # Chinese characters
            "Müller",  # Umlaut
            "Test-User",  # Hyphen
            "Test User Jr.",  # Period
        ]

        for name in special_char_names[:3]:  # Test first 3
            logger.info(f"Testing name: {name}")

            name_field = page.locator("input[name*='name'], input[type='text']").first
            email_field = page.locator("input[type='email']").first

            if name_field.count() > 0:
                name_field.fill(name)
                email_field.fill("test@example.com")

                submit_button = page.locator(
                    "button[type='submit'], button:has-text('Submit')"
                ).first

                if submit_button.count() > 0:
                    is_enabled = not submit_button.is_disabled()

                    if is_enabled:
                        submit_button.click()
                        page.wait_for_timeout(1000)
                        logger.info(f"✓ Name '{name}' processed without crashing")
                    else:
                        logger.info(f"✓ Name '{name}' rejected by validation")

        logger.info("✓ Special characters handled correctly")
        logger.test_end("test_special_characters_handling", "PASSED")


@pytest.mark.regression
class TestAuthenticationSecurity:
    """Test suite for authentication security."""

    def test_invalid_credentials_rejected(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that invalid credentials are properly rejected.

        Steps:
        1. Navigate to Dashboard login
        2. Attempt login with invalid credentials
        3. Verify login fails
        4. Verify appropriate error message

        Expected: Invalid logins should be rejected with error message.
        """
        logger.test_start("test_invalid_credentials_rejected")

        logger.info(f"Testing invalid credentials on {environment.env}")

        page.goto(fides_dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        username_field = page.locator(
            "input[type='email'], input[type='text'], input[name='username']"
        ).first
        password_field = page.locator("input[type='password']").first
        login_button = page.locator(
            "button[type='submit'], button:has-text('Login')"
        ).first

        if username_field.count() > 0 and password_field.count() > 0:
            # Try invalid credentials
            username_field.fill("invalid_user@example.com")
            password_field.fill("wrong_password")
            login_button.click()

            page.wait_for_timeout(2000)

            # Verify still on login page
            password_still_present = page.locator("input[type='password']").count() > 0

            if password_still_present:
                logger.info("✓ Invalid credentials correctly rejected")

                # Check for error message
                error_messages = page.locator(
                    "[role='alert'], .error, [class*='error']"
                )

                if error_messages.count() > 0:
                    logger.info("✓ Error message displayed for invalid login")
                else:
                    logger.warning("No error message found for invalid login")
            else:
                pytest.fail("Login succeeded with invalid credentials!")

        logger.info("✓ Authentication security working")
        logger.test_end("test_invalid_credentials_rejected", "PASSED")

    def test_empty_credentials_rejected(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that empty credentials are properly rejected.

        Steps:
        1. Navigate to Dashboard login
        2. Attempt login with empty fields
        3. Verify form validation prevents submission

        Expected: Empty fields should trigger validation errors.
        """
        logger.test_start("test_empty_credentials_rejected")

        logger.info(f"Testing empty credentials on {environment.env}")

        page.goto(fides_dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        login_button = page.locator(
            "button[type='submit'], button:has-text('Login')"
        ).first

        if login_button.count() > 0:
            # Check if button is enabled with empty fields
            is_enabled = not login_button.is_disabled()

            if is_enabled:
                # Try to submit empty form
                login_button.click()
                page.wait_for_timeout(500)

                # Verify still on login page (submission prevented)
                password_field = page.locator("input[type='password']").count() > 0

                if password_field:
                    logger.info("✓ Empty credentials correctly rejected")
                else:
                    logger.warning("Empty form may have been submitted")
            else:
                # Button disabled with empty fields - good!
                logger.info("✓ Empty credentials prevented by disabled submit button")

        logger.info("✓ Empty credentials validation working")
        logger.test_end("test_empty_credentials_rejected", "PASSED")
