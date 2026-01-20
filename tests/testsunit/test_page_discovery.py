"""
Test suite for Privacy Center page discovery and element verification.

Covers:
- Verify Privacy Center landing page is live (http://localhost:3001)
- Verify presence of header, cards, logo, and privacy policy
- Verify Cookie House is live (http://localhost:3000)
- Identify all internal links on the page
"""
from urllib.parse import urljoin, urlparse

import pytest
from playwright.sync_api import Page

from utils.logger import get_logger


logger = get_logger(__name__)


@pytest.mark.discovery
class TestPrivacyCenterPageElements:
    """Test cases for verifying Privacy Center page elements."""

    def test_privacy_center_page_is_live(self, page: Page, base_url: str):
        """
        Test that the Privacy Center landing page is accessible and loads successfully.

        Steps:
        1. Navigate to Privacy Center
        2. Verify page loads with 200 status
        3. Verify page content exists

        Expected: Privacy Center page is live and accessible at http://localhost:3001.
        """
        logger.test_start("test_privacy_center_page_is_live")

        # Navigate to Privacy Center
        response = page.goto(base_url)

        # Verify successful response
        assert response is not None, "Page should return a response"
        assert response.status == 200, f"Expected status 200, got {response.status}"

        # Verify page loaded - use domcontentloaded instead of domcontentloaded
        page.wait_for_load_state("domcontentloaded")

        # Verify page has content
        body = page.locator("body")
        assert body.is_visible(), "Page body should be visible"

        logger.info(f"Privacy Center is live at {base_url}")
        logger.info(f"Page title: {page.title()}")

        logger.test_end("test_privacy_center_page_is_live", "PASSED")

    def test_privacy_center_header_present(self, page: Page, base_url: str):
        """
        Test that the Privacy Center header is present.

        Steps:
        1. Navigate to Privacy Center
        2. Verify Cookie House logo is present
        3. Verify main heading "Take control of your data" is present
        4. Verify subtitle text is present

        Expected: Header elements are visible on the page.
        """
        logger.test_start("test_privacy_center_header_present")

        # Navigate to Privacy Center
        page.goto(base_url)
        page.wait_for_load_state("domcontentloaded")

        # Verify logo is present
        logo = page.locator("a[href*='fid.es']").first
        assert logo.is_visible(), "Cookie House logo should be visible"
        logger.info("✓ Cookie House logo is present")

        # Verify main heading
        heading = page.locator("text=Take control of your data").first
        assert heading.is_visible(), "Main heading should be visible"
        logger.info("✓ Main heading 'Take control of your data' is present")

        # Verify subtitle/description text
        subtitle = page.locator("text=/When you use our services/").first
        assert subtitle.is_visible(), "Subtitle text should be visible"
        logger.info("✓ Subtitle describing privacy commitment is present")

        logger.test_end("test_privacy_center_header_present", "PASSED")

    def test_privacy_center_three_cards_present(self, page: Page, base_url: str):
        """
        Test that all three action cards are present on Privacy Center.

        Steps:
        1. Navigate to Privacy Center
        2. Verify "Access your data" card is present
        3. Verify "Erase your data" card is present
        4. Verify "Manage your consent" card is present

        Expected: All three action cards are visible with correct text.
        """
        logger.test_start("test_privacy_center_three_cards_present")

        # Navigate to Privacy Center
        page.goto(base_url)
        page.wait_for_load_state("domcontentloaded")

        # Verify Access card
        access_card = page.locator("text=Access your data").first
        assert access_card.is_visible(), "'Access your data' card should be visible"
        logger.info("✓ 'Access your data' card is present")

        access_desc = page.locator("text=/We will provide you a report/").first
        assert access_desc.is_visible(), "Access card description should be visible"
        logger.info("  - Description: 'We will provide you a report of all your personal data.'")

        # Verify Erase card
        erase_card = page.locator("text=Erase your data").first
        assert erase_card.is_visible(), "'Erase your data' card should be visible"
        logger.info("✓ 'Erase your data' card is present")

        erase_desc = page.locator("text=/We will erase all of your personal data/").first
        assert erase_desc.is_visible(), "Erase card description should be visible"
        logger.info("  - Description: 'We will erase all of your personal data. This action cannot be undone.'")

        # Verify Manage consent card
        manage_card = page.locator("text=Manage your consent").first
        assert manage_card.is_visible(), "'Manage your consent' card should be visible"
        logger.info("✓ 'Manage your consent' card is present")

        manage_desc = page.locator("text=/Manage your consent preferences/").first
        assert manage_desc.is_visible(), "Manage card description should be visible"
        logger.info("  - Description: 'Manage your consent preferences...'")

        logger.test_end("test_privacy_center_three_cards_present", "PASSED")

    def test_privacy_center_logo_link_present(self, page: Page, base_url: str):
        """
        Test that the Cookie House logo link is present and points to correct URL.

        Steps:
        1. Navigate to Privacy Center
        2. Verify logo link exists
        3. Verify logo link points to https://fid.es

        Expected: Logo link is present and has correct href.
        """
        logger.test_start("test_privacy_center_logo_link_present")

        # Navigate to Privacy Center
        page.goto(base_url)
        page.wait_for_load_state("domcontentloaded")

        # Find logo link
        logo_link = page.locator("a[href*='fid.es']").first
        assert logo_link.is_visible(), "Logo link should be visible"

        # Verify href
        href = logo_link.get_attribute("href")
        assert href is not None, "Logo link should have href attribute"
        assert "fid.es" in href, f"Logo should link to fid.es, got {href}"

        logger.info("✓ Cookie House logo link is present")
        logger.info(f"  - Links to: {href}")

        logger.test_end("test_privacy_center_logo_link_present", "PASSED")

    def test_privacy_center_privacy_policy_link_present(self, page: Page, base_url: str):
        """
        Test that the Privacy Policy link is present in the footer.

        Steps:
        1. Navigate to Privacy Center
        2. Verify Privacy Policy link exists
        3. Verify link points to correct URL

        Expected: Privacy Policy link is present and accessible.
        """
        logger.test_start("test_privacy_center_privacy_policy_link_present")

        # Navigate to Privacy Center
        page.goto(base_url)
        page.wait_for_load_state("domcontentloaded")

        # Find Privacy Policy link
        privacy_link = page.locator("text=Privacy Policy").first
        assert privacy_link.is_visible(), "Privacy Policy link should be visible"

        # Verify it's a link
        href = privacy_link.get_attribute("href") or privacy_link.locator("xpath=..").get_attribute("href")
        assert href is not None, "Privacy Policy should be a clickable link"

        logger.info("✓ Privacy Policy link is present")
        logger.info(f"  - Links to: {href}")

        logger.test_end("test_privacy_center_privacy_policy_link_present", "PASSED")


@pytest.mark.discovery
class TestCookieHouseAvailability:
    """Test cases for verifying Cookie House availability."""

    def test_cookie_house_is_live(self, page: Page, cookie_house_url: str):
        """
        Test that the Cookie House (Test Customer Site) application is live.

        Steps:
        1. Navigate to Cookie House Test Customer Site
        2. Verify page loads with 200 status
        3. Verify page content exists

        Expected: Cookie House is live and accessible.
        """
        logger.test_start("test_cookie_house_is_live")

        # Navigate to Cookie House
        response = page.goto(cookie_house_url)

        # Verify successful response
        assert response is not None, "Page should return a response"
        assert response.status == 200, f"Expected status 200, got {response.status}"

        # Verify page loaded
        page.wait_for_load_state("domcontentloaded")

        # Verify page has content
        body = page.locator("body")
        assert body.is_visible(), "Page body should be visible"

        logger.info(f"✓ Cookie House is live at {cookie_house_url}")
        logger.info(f"  - Page title: {page.title()}")
        logger.info(f"  - Status: {response.status}")

        logger.test_end("test_cookie_house_is_live", "PASSED")


@pytest.mark.discovery
class TestPrivacyCenterLinkAnalysis:
    """Test cases for analyzing links on Privacy Center page."""

    def test_identify_all_links(self, page: Page, base_url: str):
        """
        Test to identify all links on the Privacy Center landing page.

        Steps:
        1. Navigate to Privacy Center
        2. Find all links (a, area tags with href)
        3. Identify which are internal vs external
        4. Log all links

        Expected: All links are identified and logged.
        Note: Privacy Center has no internal navigation links.
        """
        logger.test_start("test_identify_all_links")

        # Navigate to Privacy Center
        page.goto(base_url)
        page.wait_for_load_state("domcontentloaded")

        # Get base domain for comparison
        parsed_base = urlparse(base_url)

        # Find all links
        all_links = page.locator("a[href], area[href]").all()

        internal_links = []
        external_links = []

        logger.info(f"\n{'='*80}")
        logger.info(f"ANALYZING LINKS ON: {base_url}")
        logger.info(f"{'='*80}\n")

        for link in all_links:
            try:
                href = link.get_attribute("href")
                text = link.inner_text().strip() if link.inner_text() else "[No text]"

                if not href:
                    continue

                # Resolve relative URLs
                absolute_url = urljoin(base_url, href)
                parsed_url = urlparse(absolute_url)

                # Check if internal
                if parsed_url.netloc == parsed_base.netloc or not parsed_url.netloc:
                    internal_links.append({
                        'href': href,
                        'absolute_url': absolute_url,
                        'text': text,
                        'path': parsed_url.path,
                        'fragment': parsed_url.fragment
                    })
                else:
                    external_links.append({
                        'href': href,
                        'absolute_url': absolute_url,
                        'text': text
                    })
            except Exception as e:
                logger.warning(f"Error processing link: {e}")

        # Log internal links
        logger.info(f"\n{'='*80}")
        logger.info(f"INTERNAL LINKS FOUND: {len(internal_links)}")
        logger.info(f"{'='*80}\n")

        for idx, link in enumerate(internal_links, 1):
            logger.info(f"{idx}. Text: '{link['text']}'")
            logger.info(f"   Original href: {link['href']}")
            logger.info(f"   Absolute URL: {link['absolute_url']}")
            logger.info(f"   Path: {link['path']}")
            if link['fragment']:
                logger.info(f"   Fragment: #{link['fragment']}")
            logger.info("")

        # Log external links
        logger.info(f"\n{'='*80}")
        logger.info(f"EXTERNAL LINKS FOUND: {len(external_links)}")
        logger.info(f"{'='*80}\n")

        for idx, link in enumerate(external_links, 1):
            logger.info(f"{idx}. Text: '{link['text']}'")
            logger.info(f"   URL: {link['absolute_url']}")
            logger.info("")

        # Summary
        logger.info(f"\n{'='*80}")
        logger.info("SUMMARY")
        logger.info(f"{'='*80}")
        logger.info(f"Total links found: {len(all_links)}")
        logger.info(f"Internal links: {len(internal_links)}")
        logger.info(f"External links: {len(external_links)}")
        logger.info(f"{'='*80}\n")

        # Note: Privacy Center has no internal navigation, only external links
        logger.info("Note: Privacy Center is a single-page application with no internal navigation links.")

        logger.test_end("test_identify_all_links", "PASSED")
