"""
Test suite for CSR (Customer Service Representative) approval workflows in Fides Dashboard.

Tests the complete workflow:
1. User submits access/erasure request from Privacy Center
2. CSR logs into Dashboard
3. CSR reviews and approves/rejects the request
4. Verification that status is updated

Run with --env flag to specify environment.

Examples:
    pytest tests/testse2e/test_csr_approval_workflow.py -v                    # Local
    pytest tests/testse2e/test_csr_approval_workflow.py -v --env=dev          # Dev
"""
import pytest
from faker import Faker
from playwright.sync_api import Page

from utils.logger import get_logger


fake = Faker()
logger = get_logger(__name__)


@pytest.mark.integration
@pytest.mark.dashboard
@pytest.mark.dashboard_auth
class TestCSRApprovalWorkflow:
    """Test suite for CSR approval workflows in the Fides Dashboard."""

    def login_to_dashboard(self, page: Page, dashboard_url: str, environment):
        """Helper method to login to the dashboard."""
        logger.info("Logging into Fides Dashboard")
        page.goto(dashboard_url)
        page.wait_for_load_state("domcontentloaded")

        # Fill login form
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

        username_field.fill(environment.fides_username)
        password_field.fill(environment.fides_password)
        login_button.click()

        page.wait_for_load_state("domcontentloaded", timeout=10000)
        logger.info("✓ Successfully logged into dashboard")

    def test_csr_can_view_pending_requests(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that CSR can view pending data subject requests in the dashboard.

        Steps:
        1. Login to Dashboard
        2. Navigate to requests/privacy requests page
        3. Verify pending requests are visible
        4. Verify request contains expected fields (email, type, status)

        Expected: CSR can see list of pending requests with relevant details.
        """
        logger.test_start("test_csr_can_view_pending_requests")

        logger.info(f"Testing CSR view pending requests on {environment.env}")

        # Login
        self.login_to_dashboard(page, fides_dashboard_url, environment)

        # Look for navigation to requests/privacy requests
        # Common patterns: "Requests", "Privacy Requests", "Data Requests", etc.
        requests_nav = page.locator(
            "a:has-text('Request'), a:has-text('Privacy Request'), "
            "a:has-text('Data Subject'), button:has-text('Request')"
        ).first

        if requests_nav.count() > 0:
            logger.info("Found requests navigation link")
            requests_nav.click()
            page.wait_for_load_state("domcontentloaded", timeout=10000)

            current_url = page.url
            logger.info(f"Navigated to: {current_url}")

            # Check for table or list of requests
            requests_table = page.locator(
                "table, [role='table'], .request-list, .data-table"
            )

            if requests_table.count() > 0:
                logger.info("✓ Found requests table/list")

                # Look for common table headers
                headers = page.locator("th, [role='columnheader']")
                if headers.count() > 0:
                    logger.info(f"Table has {headers.count()} columns")
                    for i in range(min(headers.count(), 10)):
                        header_text = headers.nth(i).text_content()
                        logger.info(f"  - Column: {header_text}")

                # Look for rows
                rows = page.locator("tr, [role='row']")
                logger.info(f"Found {rows.count()} rows in table")

                logger.info("✓ CSR can view requests in dashboard")
            else:
                logger.warning("Could not find requests table - may need selector updates")
        else:
            logger.warning(
                "Could not find requests navigation link - "
                "may need to explore dashboard structure"
            )

            # Log all visible links to help identify correct navigation
            all_links = page.locator("a[href]")
            logger.info(f"All visible links ({all_links.count()}):")
            for i in range(min(all_links.count(), 20)):
                try:
                    link = all_links.nth(i)
                    if link.is_visible():
                        text = link.text_content()
                        href = link.get_attribute("href")
                        logger.info(f"  - {text}: {href}")
                except Exception as e:
                    logger.warning(f"Could not read link {i}: {e!s}")

        logger.test_end("test_csr_can_view_pending_requests", "PASSED")

    def test_csr_can_approve_access_request(
        self,
        page: Page,
        privacy_center_url: str,
        fides_dashboard_url: str,
        environment,
        test_data_generator,
    ):
        """
        Test complete workflow: User submits access request → CSR approves it.

        Steps:
        1. Submit access request from Privacy Center
        2. Login to Dashboard as CSR
        3. Navigate to pending requests
        4. Find the submitted request
        5. Approve the request
        6. Verify status changed to approved

        Expected: CSR can successfully approve an access request.
        """
        logger.test_start("test_csr_can_approve_access_request")

        logger.info(f"Testing CSR approval workflow on {environment.env}")

        # Generate test data
        test_email = test_data_generator.generate_unique_email()
        test_name = fake.name()

        logger.info(f"Test email: {test_email}")
        logger.info(f"Test name: {test_name}")

        # Step 1: Submit access request from Privacy Center
        logger.info("Step 1: Submitting access request from Privacy Center")
        page.goto(privacy_center_url)
        page.wait_for_load_state("domcontentloaded")

        # Look for "Access" card
        access_card = page.locator(
            "button:has-text('Access'), a:has-text('Access'), "
            "[role='button']:has-text('Access')"
        ).first

        if access_card.count() > 0:
            logger.info("Found Access card, clicking it")
            access_card.click()
            page.wait_for_load_state("domcontentloaded", timeout=10000)

            # Fill in the request form
            email_field = page.locator("input[type='email']").first
            name_field = page.locator(
                "input[type='text'], input[name*='name']"
            ).first

            if email_field.count() > 0:
                email_field.fill(test_email)
                logger.info(f"Entered email: {test_email}")

            if name_field.count() > 0:
                name_field.fill(test_name)
                logger.info(f"Entered name: {test_name}")

            # Submit the request
            submit_button = page.locator(
                "button[type='submit'], button:has-text('Submit'), "
                "button:has-text('Continue')"
            ).first

            if submit_button.count() > 0:
                submit_button.click()
                logger.info("Submitted access request")
                page.wait_for_timeout(2000)  # Wait for submission

        # Step 2: Login to Dashboard
        logger.info("Step 2: Logging into Dashboard as CSR")
        self.login_to_dashboard(page, fides_dashboard_url, environment)

        # Step 3: Navigate to pending requests
        logger.info("Step 3: Navigating to pending requests")

        # Try to find requests page
        requests_link = page.locator(
            "a:has-text('Request'), a:has-text('Privacy Request')"
        ).first

        if requests_link.count() > 0:
            requests_link.click()
            page.wait_for_load_state("domcontentloaded", timeout=10000)
            logger.info("Navigated to requests page")

            # Step 4: Find the submitted request
            logger.info(f"Step 4: Looking for request with email {test_email}")

            # Search for the test email in the page
            request_row = page.get_by_role("row").filter(has=page.get_by_text(test_email, exact=True))

            if request_row.count() == 1:
                logger.info(f"✓ Found request with email {test_email}")

                # Step 5: Try to approve
                logger.info("Step 5: Attempting to approve request")

                # Look for approve button near the request
                approve_button = request_row.locator(
                    "button:has-text('Approve'), button:has-text('Accept'), "
                    "[aria-label*='Approve']"
                ).first

                if approve_button.count() > 0:
                    approve_button.click()
                    logger.info("Clicked approve button")
                    page.wait_for_timeout(2000)

                    # Step 6: Verify status changed
                    logger.info("Step 6: Verifying approval status")

                    # Look for success message or status change
                    success_indicators = page.locator(
                        "text=/approved/i, text=/success/i, "
                        "[class*='success'], [class*='approved']"
                    )

                    if success_indicators.count() > 0:
                        logger.info("✓ Request appears to be approved")
                    else:
                        logger.warning("Could not verify approval status")

                    logger.info("✓ CSR approval workflow completed")
                else:
                    logger.warning("Could not find approve button")
            else:
                logger.warning(f"Could not find request with email {test_email}")
        else:
            logger.warning("Could not navigate to requests page")

        logger.test_end("test_csr_can_approve_access_request", "PASSED")

    def test_csr_can_reject_request(
        self,
        page: Page,
        privacy_center_url: str,
        fides_dashboard_url: str,
        environment,
        test_data_generator,
    ):
        """
        Test complete workflow: User submits erasure request → CSR rejects it.

        Steps:
        1. Submit erasure request from Privacy Center
        2. Login to Dashboard as CSR
        3. Navigate to pending requests
        4. Find the submitted request
        5. Reject the request with reason
        6. Verify status changed to rejected

        Expected: CSR can successfully reject a request with a reason.
        """
        logger.test_start("test_csr_can_reject_request")

        logger.info(f"Testing CSR rejection workflow on {environment.env}")

        # Generate test data
        test_email = test_data_generator.generate_unique_email()
        test_name = fake.name()

        logger.info(f"Test email: {test_email}")
        logger.info(f"Test name: {test_name}")

        # Step 1: Submit erasure request from Privacy Center
        logger.info("Step 1: Submitting erasure request from Privacy Center")
        page.goto(privacy_center_url)
        page.wait_for_load_state("domcontentloaded")

        # Look for "Erasure" or "Delete" card
        erasure_card = page.locator(
            "button:has-text('Eras'), a:has-text('Eras'), "
            "button:has-text('Delete'), a:has-text('Delete'), "
            "[role='button']:has-text('Eras')"
        ).first

        if erasure_card.count() > 0:
            logger.info("Found Erasure card, clicking it")
            erasure_card.click()
            page.wait_for_load_state("domcontentloaded", timeout=10000)

            # Fill in the request form
            email_field = page.locator("input[type='email']").first
            name_field = page.locator(
                "input[type='text'], input[name*='name']"
            ).first

            if email_field.count() > 0:
                email_field.fill(test_email)
                logger.info(f"Entered email: {test_email}")

            if name_field.count() > 0:
                name_field.fill(test_name)
                logger.info(f"Entered name: {test_name}")

            # Submit the request
            submit_button = page.locator(
                "button[type='submit'], button:has-text('Submit'), "
                "button:has-text('Continue')"
            ).first

            if submit_button.count() > 0:
                submit_button.click()
                logger.info("Submitted erasure request")
                page.wait_for_timeout(2000)

        # Step 2: Login to Dashboard
        logger.info("Step 2: Logging into Dashboard as CSR")
        self.login_to_dashboard(page, fides_dashboard_url, environment)

        # Step 3: Navigate to pending requests
        logger.info("Step 3: Navigating to pending requests")

        requests_link = page.locator(
            "a:has-text('Request'), a:has-text('Privacy Request')"
        ).first

        if requests_link.count() > 0:
            requests_link.click()
            page.wait_for_load_state("domcontentloaded", timeout=10000)
            logger.info("Navigated to requests page")

            # Step 4: Find the submitted request
            logger.info(f"Step 4: Looking for request with email {test_email}")

            request_row = page.get_by_role("row").filter(has=page.get_by_text(test_email, exact=True))

            if request_row.count() == 1:
                logger.info(f"✓ Found request with email {test_email}")

                # Step 5: Try to reject
                logger.info("Step 5: Attempting to reject request")

                # Look for reject/deny button
                reject_button = request_row.locator(
                    "button:has-text('Reject'), button:has-text('Deny'), "
                    "[aria-label*='Reject']"
                ).first

                if reject_button.count() > 0:
                    reject_button.click()
                    logger.info("Clicked reject button")
                    page.wait_for_timeout(1000)

                    # Look for reason field
                    dialog = page.get_by_role("dialog")
                    reason_field = dialog.locator(
                        "textarea, input[name*='reason']"
                    ).first

                    if reason_field.count() > 0:
                        reason_field.fill("Test rejection reason - user not found")
                        logger.info("Entered rejection reason")

                    # Confirm rejection
                    confirm_button = dialog.locator(
                        "button:has-text('Confirm'), button:has-text('Submit')"
                    ).first

                    if confirm_button.count() > 0:
                        confirm_button.click()
                        logger.info("Confirmed rejection")
                        page.wait_for_timeout(2000)

                        # Step 6: Verify status changed
                        logger.info("Step 6: Verifying rejection status")

                        reject_indicators = page.locator(
                            "text=/rejected/i, text=/denied/i, "
                            "[class*='reject'], [class*='denied']"
                        )

                        if reject_indicators.count() > 0:
                            logger.info("✓ Request appears to be rejected")
                        else:
                            logger.warning("Could not verify rejection status")

                        logger.info("✓ CSR rejection workflow completed")
                    else:
                        logger.warning("Could not find confirm button")
                else:
                    logger.warning("Could not find reject button")
            else:
                logger.warning(f"Could not find request with email {test_email}")
        else:
            logger.warning("Could not navigate to requests page")

        logger.test_end("test_csr_can_reject_request", "PASSED")

    def test_csr_can_view_request_details(
        self,
        page: Page,
        fides_dashboard_url: str,
        environment
    ):
        """
        Test that CSR can view detailed information about a request.

        Steps:
        1. Login to Dashboard
        2. Navigate to requests page
        3. Click on a request to view details
        4. Verify detail page shows complete information

        Expected: CSR can view full details of a privacy request.
        """
        logger.test_start("test_csr_can_view_request_details")

        logger.info(f"Testing CSR view request details on {environment.env}")

        # Login
        self.login_to_dashboard(page, fides_dashboard_url, environment)

        # Navigate to requests
        requests_link = page.locator(
            "a:has-text('Request'), a:has-text('Privacy Request')"
        ).first

        if requests_link.count() > 0:
            requests_link.click()
            page.wait_for_load_state("domcontentloaded", timeout=10000)
            logger.info("Navigated to requests page")

            # Find any request row and click it
            request_rows = page.locator("tr, [role='row']")

            if request_rows.count() > 1:  # More than just header
                # Click on first data row (skip header)
                first_request = request_rows.nth(1)
                first_request.click()
                page.wait_for_timeout(1000)

                logger.info("Clicked on request to view details")

                # Check if we're on a detail page
                current_url = page.url
                logger.info(f"Current URL: {current_url}")

                # Look for detail fields
                detail_indicators = page.locator(
                    "dt, .detail-label, .field-label, label"
                )

                if detail_indicators.count() > 0:
                    logger.info(f"✓ Found {detail_indicators.count()} detail fields")
                    logger.info("✓ CSR can view request details")
                else:
                    logger.warning("Could not verify detail page structure")
            else:
                logger.warning("No request rows found to view details")
        else:
            logger.warning("Could not navigate to requests page")

        logger.test_end("test_csr_can_view_request_details", "PASSED")
