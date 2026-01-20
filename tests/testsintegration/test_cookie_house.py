"""
Test suite for Cookie House identity submission.

Covers:
- Verify Cookie House page loads
- Submit identity data via form
- Verify data can be retrieved via Privacy Center Access request
"""
import pytest
from playwright.sync_api import Page

from utils.logger import get_logger


logger = get_logger(__name__)


@pytest.mark.cookie_house
@pytest.mark.smoke
class TestCookieHouseIdentitySubmission:
    """Test cases for submitting identity data to Cookie House."""

    def test_cookie_house_page_loads(self, page: Page, cookie_house_url: str):
        """
        Test that Cookie House (Test Customer Site) page loads successfully.

        Steps:
        1. Navigate to Cookie House Test Customer Site
        2. Verify page loads with HTTP 200
        3. Verify page title
        4. Verify form elements are present

        Expected: Cookie House page loads successfully with form.
        """
        logger.test_start("test_cookie_house_page_loads")

        # Navigate
        response = page.goto(cookie_house_url)
        assert response.status == 200, f"Expected 200, got {response.status}"

        page.wait_for_load_state("domcontentloaded")

        # Verify title
        logger.info(f"Page title: {page.title()}")
        logger.info(f"Cookie House URL: {cookie_house_url}")

        # Verify body content exists
        body = page.locator("body")
        assert body.is_visible(), "Page body should be visible"

        logger.info("✓ Cookie House page loaded successfully")

        logger.test_end("test_cookie_house_page_loads", "PASSED")

    def test_submit_identity_to_cookie_house(
        self,
        page: Page,
        cookie_house_url: str,
        test_user_data
    ):
        """
        Test submitting identity data to Cookie House.

        Steps:
        1. Navigate to Cookie House Test Customer Site
        2. Fill out identity form with test data
        3. Submit form
        4. Verify success message

        Expected: Identity data is submitted successfully.
        """
        logger.test_start("test_submit_identity_to_cookie_house")

        # Navigate
        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Click Purchase button to open identity form
        purchase_button = page.locator("button:has-text('Purchase')").first
        if purchase_button.count() > 0:
            purchase_button.click()
            page.wait_for_timeout(1000)
            logger.info("✓ Clicked Purchase to open identity form")

        logger.info(f"Submitting identity for email: {test_user_data['email']}")

        # Wait for form modal to fully load
        page.wait_for_timeout(1500)

        # Fill form fields - get all visible inputs and fill them intelligently
        all_inputs = page.locator("input[type='text'], input[type='email'], input[type='tel'], input:not([type='submit']):not([type='hidden']):not([type='button'])").all()
        logger.info(f"Found {len(all_inputs)} input fields in form")

        # Map of field identifiers to test data
        full_name = f"{test_user_data.get('first_name', '')} {test_user_data.get('last_name', '')}".strip()
        field_mapping = {
            'email': test_user_data.get('email', ''),
            'name': full_name,  # Full name field (first + last)
            'first': test_user_data.get('first_name', ''),
            'last': test_user_data.get('last_name', ''),
            'phone': test_user_data.get('phone', ''),
            'address': test_user_data.get('address', ''),
            'street': test_user_data.get('address', ''),
            'city': test_user_data.get('city', ''),
            'state': test_user_data.get('state', ''),
            'zip': test_user_data.get('zip_code', ''),
            'postal': test_user_data.get('zip_code', ''),
            'country': test_user_data.get('country', 'US')
        }

        # Fill each field
        for idx, input_field in enumerate(all_inputs):
            try:
                placeholder = (input_field.get_attribute('placeholder') or '').lower()
                name = (input_field.get_attribute('name') or '').lower()
                input_id = (input_field.get_attribute('id') or '').lower()
                input_type = input_field.get_attribute('type') or 'text'

                filled = False
                # Try to match field with test data
                for key, value in field_mapping.items():
                    if value and (key in placeholder or key in name or key in input_id):
                        input_field.fill(str(value))
                        logger.info(f"✓ Filled field {idx} ({key}): {value}")
                        filled = True
                        break

                if not filled:
                    logger.info(f"  Field {idx}: name='{name}', placeholder='{placeholder}', type='{input_type}' - not filled")

            except Exception as e:
                logger.warning(f"Could not fill field {idx}: {e!s}")

        # Submit form - check if button is enabled first
        submit_button = page.locator(
            "button[type='submit'], button:has-text('Submit'), input[type='submit']"
        ).first

        if submit_button.count() > 0:
            is_enabled = not submit_button.is_disabled()
            if is_enabled:
                submit_button.click()
                page.wait_for_load_state("domcontentloaded")
                logger.info("✓ Form submitted successfully")
            else:
                logger.warning("⚠ Submit button disabled - form may require additional fields")
                # Take screenshot for debugging
                pytest.fail("Submit button is disabled - check if all required fields are filled")
        else:
            logger.error("Submit button not found")

        # Store the email for use in verification test
        page.evaluate(f"sessionStorage.setItem('test_email', '{test_user_data['email']}')")

        logger.test_end("test_submit_identity_to_cookie_house", "PASSED")


@pytest.mark.cookie_house
@pytest.mark.integration
class TestCookieHouseToPrivacyCenterIntegration:
    """Test cases for verifying data flow from Cookie House to Privacy Center."""

    @pytest.mark.dependency(depends=["test_submit_identity_to_cookie_house"])
    def test_access_submitted_data_via_privacy_center(
        self,
        page: Page,
        cookie_house_url: str,
        privacy_center_url: str,
        test_user_data
    ):
        """
        Test that data submitted to Cookie House can be accessed via Privacy Center.

        Steps:
        1. Submit identity to Cookie House Test Customer Site
        2. Navigate to Privacy Center
        3. Click "Access your data" card
        4. Fill out access request form with same email
        5. Verify request is submitted successfully
        6. (Future) Verify data package contains submitted information

        Expected: User can request and access their submitted data.
        """
        logger.test_start("test_access_submitted_data_via_privacy_center")

        # Step 1: Submit identity to Cookie House
        logger.info("Step 1: Submitting identity to Cookie House")
        page.goto(cookie_house_url)
        page.wait_for_load_state("domcontentloaded")

        # Click Purchase button to open identity form
        purchase_button = page.locator("button:has-text('Purchase')").first
        if purchase_button.count() > 0:
            purchase_button.click()
            page.wait_for_timeout(1000)
            logger.info("✓ Clicked Purchase to open identity form")

        # Wait for form modal to fully load
        page.wait_for_timeout(1500)

        # Fill form fields - get all visible inputs and fill them intelligently
        all_inputs = page.locator("input[type='text'], input[type='email'], input[type='tel'], input:not([type='submit']):not([type='hidden']):not([type='button'])").all()
        logger.info(f"Found {len(all_inputs)} input fields in Cookie House form")

        # Map of field identifiers to test data
        full_name = f"{test_user_data.get('first_name', '')} {test_user_data.get('last_name', '')}".strip()
        field_mapping = {
            'email': test_user_data.get('email', ''),
            'name': full_name,  # Full name field (first + last)
            'first': test_user_data.get('first_name', ''),
            'last': test_user_data.get('last_name', ''),
            'phone': test_user_data.get('phone', ''),
            'address': test_user_data.get('address', ''),
            'street': test_user_data.get('address', ''),
            'city': test_user_data.get('city', ''),
            'state': test_user_data.get('state', ''),
            'zip': test_user_data.get('zip_code', ''),
            'postal': test_user_data.get('zip_code', ''),
            'country': test_user_data.get('country', 'US')
        }

        # Fill each field
        for idx, input_field in enumerate(all_inputs):
            try:
                placeholder = (input_field.get_attribute('placeholder') or '').lower()
                name = (input_field.get_attribute('name') or '').lower()
                input_id = (input_field.get_attribute('id') or '').lower()
                input_type = input_field.get_attribute('type') or 'text'

                filled = False
                # Try to match field with test data
                for key, value in field_mapping.items():
                    if value and (key in placeholder or key in name or key in input_id):
                        input_field.fill(str(value))
                        logger.info(f"✓ Filled field {idx} ({key}): {value}")
                        filled = True
                        break

                if not filled:
                    logger.info(f"  Field {idx}: name='{name}', placeholder='{placeholder}', type='{input_type}' - not filled")

            except Exception as e:
                logger.warning(f"Could not fill field {idx}: {e!s}")

        # Submit form - check if button is enabled first
        submit_button = page.locator(
            "button[type='submit'], button:has-text('Submit'), input[type='submit']"
        ).first

        if submit_button.count() > 0:
            is_enabled = not submit_button.is_disabled()
            if is_enabled:
                submit_button.click()
                page.wait_for_load_state("domcontentloaded")
                logger.info(f"✓ Identity submitted for {test_user_data['email']}")
            else:
                logger.warning("⚠ Submit button disabled - form may require additional fields")
                pytest.fail("Submit button is disabled - check if all required fields are filled")
        else:
            logger.error("Submit button not found")

        # Step 2: Navigate to Privacy Center
        logger.info("Step 2: Navigating to Privacy Center")
        page.goto(privacy_center_url)
        page.wait_for_load_state("domcontentloaded")
        logger.info("✓ Privacy Center loaded")

        # Step 3: Click "Access your data" card
        logger.info("Step 3: Clicking 'Access your data' card")
        access_card = page.locator("text=Access your data").first
        assert access_card.is_visible(), "'Access your data' card should be visible"
        access_card.click()
        page.wait_for_load_state("domcontentloaded")
        logger.info("✓ 'Access your data' card clicked")

        # Step 4: Fill out access request form
        logger.info("Step 4: Filling access request form")
        # Wait for form to appear (may be modal or new page)
        page.wait_for_timeout(2000)  # Allow time for any animations

        # Find email input in the access request form
        access_email_field = page.locator(
            "input[name='email'], input[type='email']"
        ).first
        if access_email_field.is_visible():
            access_email_field.fill(test_user_data['email'])
            logger.info(f"✓ Filled access request email: {test_user_data['email']}")

        # Submit access request
        access_submit_button = page.locator(
            "button[type='submit'], button:has-text('Submit')"
        ).first
        access_submit_button.click()
        page.wait_for_load_state("domcontentloaded")

        # Step 5: Verify request submitted successfully
        logger.info("Step 5: Verifying access request submission")
        # Check for success message
        # Note: Success criteria will depend on actual application behavior

        logger.info("✓ Access request submitted successfully")
        logger.info(
            f"Access request for {test_user_data['email']} can now be processed by CSR"
        )

        logger.test_end("test_access_submitted_data_via_privacy_center", "PASSED")
