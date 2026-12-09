import os
import shlex
from functools import cache

import pytest

from config.config import Config
from utils.test_data import TestDataGenerator


LIVE_SUITES = {"testse2e", "testsintegration", "testssecurity", "testsunit"}


def pytest_addoption(parser):
    parser.addoption(
        "--run-live",
        action="store_true",
        help="Run tests against a disposable DSR tenant.",
    )
    parser.addoption(
        "--env",
        choices=("local", "dev", "prod"),
        help="Target profile (defaults to PYTEST_ENV or local).",
    )


def pytest_configure(config):
    if config.getoption("--run-live") and _target_environment(config) not in (
        "local",
        "dev",
    ):
        raise pytest.UsageError(
            "Live DSR tests require --env=local or --env=dev; prod is not supported."
        )


def _target_environment(config):
    return config.getoption("--env") or os.getenv("PYTEST_ENV", "local")


def pytest_collection_modifyitems(config, items):
    for item in items:
        if item.path.parent.name in LIVE_SUITES or "page" in item.fixturenames:
            item.add_marker(pytest.mark.live)
            if not config.getoption("--run-live"):
                item.add_marker(
                    pytest.mark.skip(
                        reason="requires --run-live and a disposable DSR tenant"
                    )
                )


@pytest.fixture(scope="session")
def environment(pytestconfig):
    return _environment(pytestconfig)


@cache
def _environment(pytestconfig):
    return Config(_target_environment(pytestconfig))


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    if item.config.getoption("--run-live") and item.get_closest_marker(
        "dashboard_auth"
    ):
        environment = _environment(item.config)
        if not (environment.fides_username.strip() and environment.fides_password):
            pytest.fail(
                "Set FIDES_USERNAME and FIDES_PASSWORD to run authenticated dashboard tests.",
                pytrace=False,
            )


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args, environment, pytestconfig):
    launch_args = {
        "headless": environment.headless,
        "slow_mo": environment.slow_mo,
        **browser_type_launch_args,
    }
    if _slowmo_was_set(pytestconfig):
        launch_args["slow_mo"] = pytestconfig.getoption("--slowmo")
    return launch_args


def _slowmo_was_set(config):
    args = [
        *config.getini("addopts"),
        *shlex.split(os.getenv("PYTEST_ADDOPTS", "")),
        *config.invocation_params.args,
    ]
    for arg in args:
        if arg == "--":
            break
        if arg == "--slowmo" or arg.startswith("--slowmo="):
            return True
    return False


@pytest.fixture
def context(context, environment):
    context.set_default_timeout(environment.default_timeout)
    context.set_default_navigation_timeout(environment.navigation_timeout)
    return context


@pytest.fixture(scope="session")
def base_url(environment):
    return environment.base_url


@pytest.fixture(scope="session")
def privacy_center_url(environment):
    return environment.privacy_center_url


@pytest.fixture(scope="session")
def cookie_house_url(environment):
    return environment.cookie_house_url


@pytest.fixture(scope="session")
def fides_dashboard_url(environment):
    return environment.fides_dashboard_url


@pytest.fixture
def test_user_data(environment, test_data_generator):
    return test_data_generator.generate_user_data(environment.test_email_domain)


@pytest.fixture
def test_data_generator(environment):
    return TestDataGenerator(email_domain=environment.test_email_domain)
