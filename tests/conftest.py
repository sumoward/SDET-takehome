"""
Pytest configuration and fixtures for DSR testing.
Configures Playwright, browser settings, and provides reusable fixtures.
"""
import os
from collections.abc import Generator
from pathlib import Path

import pytest
from playwright.sync_api import Browser, BrowserContext, Page

from config.config import get_config
from utils.logger import get_logger
from utils.test_data import get_test_data_generator


logger = get_logger("conftest")


def pytest_addoption(parser):
    """Add custom command line options for pytest."""
    parser.addoption(
        "--env",
        action="store",
        default="local",
        help="Environment to run tests against: local, dev, prod"
    )


@pytest.fixture(scope="session")
def environment(request):
    """
    Get environment configuration.

    Returns:
        Config object for the specified environment.
    """
    env = request.config.getoption("--env")
    os.environ['PYTEST_ENV'] = env
    config = get_config(env)
    logger.info(f"Running tests in environment: {env}")
    return config


@pytest.fixture(scope="session")
def browser_type_launch_args(environment):
    """
    Configure browser launch arguments.

    Returns:
        Dictionary of browser launch arguments.
    """
    return {
        "headless": environment.headless,
        "slow_mo": environment.slow_mo,
        "args": [
            "--disable-blink-features=AutomationControlled",
        ]
    }


@pytest.fixture(scope="session")
def browser_context_args(environment):
    """
    Configure browser context arguments.

    Returns:
        Dictionary of browser context arguments.
    """
    # Create directories for artifacts
    screenshot_dir = Path(environment.screenshot_dir)
    video_dir = Path(environment.report_dir) / "videos"
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    return {
        "viewport": {"width": 1920, "height": 1080},
        "record_video_dir": str(video_dir) if environment.video_on_failure else None,
        "record_video_size": {"width": 1920, "height": 1080},
    }


@pytest.fixture
def context(browser: Browser, browser_context_args, environment):
    """
    Create a new browser context for each test.

    Args:
        browser: Playwright browser instance.
        browser_context_args: Browser context configuration.
        environment: Environment configuration.

    Yields:
        Browser context.
    """
    context = browser.new_context(**browser_context_args)
    context.set_default_timeout(environment.default_timeout)
    context.set_default_navigation_timeout(environment.navigation_timeout)

    # Enable tracing for debugging
    if environment.trace_on_failure:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    yield context

    # Stop tracing
    if environment.trace_on_failure:
        trace_dir = Path(environment.report_dir) / "traces"
        trace_dir.mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=str(trace_dir / "trace.zip"))

    context.close()


@pytest.fixture
def page(context: BrowserContext, environment) -> Generator[Page, None, None]:
    """
    Create a new page for each test.

    Args:
        context: Browser context.
        environment: Environment configuration.

    Yields:
        Playwright Page object.
    """
    page = context.new_page()

    yield page

    # Capture screenshot on failure
    if environment.screenshot_on_failure:
        # This will be handled in pytest_runtest_makereport hook
        pass

    page.close()


@pytest.fixture(scope="session")
def base_url(environment):
    """
    Get base URL for the application (Privacy Center by default).

    Args:
        environment: Environment configuration.

    Returns:
        Base URL string (Privacy Center).
    """
    return environment.base_url


@pytest.fixture(scope="session")
def privacy_center_url(environment):
    """
    Get Privacy Center URL.

    Args:
        environment: Environment configuration.

    Returns:
        Privacy Center URL string.
    """
    return environment.privacy_center_url


@pytest.fixture(scope="session")
def cookie_house_url(environment):
    """
    Get Cookie House (Test Customer Site) URL.

    Args:
        environment: Environment configuration.

    Returns:
        Cookie House URL string.
    """
    return environment.cookie_house_url


@pytest.fixture(scope="session")
def fides_dashboard_url(environment):
    """
    Get Fides Cloud Dashboard URL.

    Args:
        environment: Environment configuration.

    Returns:
        Fides Dashboard URL string.
    """
    return environment.fides_dashboard_url


@pytest.fixture
def test_user_data(environment):
    """
    Generate test user data for a test.

    Args:
        environment: Environment configuration.

    Returns:
        Dictionary containing test user data.
    """
    generator = get_test_data_generator()
    return generator.generate_user_data(environment.test_email_domain)


@pytest.fixture
def test_data_generator():
    """
    Get test data generator instance.

    Returns:
        TestDataGenerator instance.
    """
    return get_test_data_generator()


def pytest_runtest_makereport(item, call):
    """
    Hook to capture screenshots and additional info on test failure.

    Args:
        item: Test item.
        call: Test call info.
    """
    if call.when == "call" and call.excinfo is not None:
        # Test failed
        logger.error(f"Test failed: {item.name}")

        # Try to capture screenshot if page fixture is available
        try:
            page = item.funcargs.get('page')
            environment = item.funcargs.get('environment')

            if page and environment:
                screenshot_dir = Path(environment.screenshot_dir)
                screenshot_dir.mkdir(parents=True, exist_ok=True)

                screenshot_path = screenshot_dir / f"{item.name}_failure.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"Screenshot saved: {screenshot_path}")

                # Attach screenshot to HTML report
                if hasattr(item.config, '_html'):
                    from pytest_html import extras
                    item.config._html.append(extras.png(str(screenshot_path)))
        except Exception as e:
            logger.error(f"Failed to capture screenshot: {e!s}")


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment(environment):
    """
    Setup test environment before running tests.

    Args:
        environment: Environment configuration.
    """
    logger.info("=" * 80)
    logger.info("TEST EXECUTION STARTED")
    logger.info(f"Environment: {environment.env}")
    logger.info(f"Base URL: {environment.base_url}")
    logger.info(f"Browser: {environment.browser}")
    logger.info(f"Headless: {environment.headless}")
    logger.info("=" * 80)

    # Create report directories
    Path(environment.report_dir).mkdir(parents=True, exist_ok=True)
    Path(environment.screenshot_dir).mkdir(parents=True, exist_ok=True)

    yield

    logger.info("=" * 80)
    logger.info("TEST EXECUTION COMPLETED")
    logger.info("=" * 80)
