# Pytest Testing Guide

## Table of Contents
1. [Running Tests](#running-tests)
2. [Test Organization](#test-organization)
3. [Pytest Markers](#pytest-markers)
4. [Environment Configuration](#environment-configuration)
5. [Headless Mode](#headless-mode)
6. [Common Test Commands](#common-test-commands)
7. [Fixtures](#fixtures)

---

## Running Tests

### Basic Test Execution

```bash
# Run all tests
pytest

# Run tests in a specific directory
pytest tests/testsintegration/

# Run a specific test file
pytest tests/testsintegration/test_access_request.py

# Run a specific test class
pytest tests/testsintegration/test_access_request.py::TestAccessRequestHappyPath

# Run a specific test method
pytest tests/testsintegration/test_access_request.py::TestAccessRequestHappyPath::test_submit_access_request
```

### Environment-Specific Execution

```bash
# Run against local environment (default)
pytest --env=local

# Run against dev/staging environment
pytest --env=dev

# Run against prod environment
pytest --env=prod
```

### Headless Mode Execution

```bash
# Run tests in headless mode (no browser UI)
# Option 1: Modify config/environments.yml and set headless: true
pytest --env=local

# Option 2: Override in command line (requires custom implementation)
# The headless setting is configured per environment in environments.yml
```

**Current Headless Settings:**
- **local**: `headless: false` - Shows browser for debugging
- **dev**: `headless: false` - Shows browser for debugging
- **prod**: `headless: true` - Runs headless in production

To run tests headless in local/dev, edit `config/environments.yml`:
```yaml
local:
  headless: true  # Change from false to true
```

---

## Test Organization

Tests are organized by type in separate directories:

```
tests/
├── testse2e/           # End-to-end integration tests
├── testsintegration/   # Integration tests
├── testssecurity/      # Security vulnerability tests
├── testsunit/          # Unit and smoke tests
└── conftest.py         # Shared fixtures and configuration
```

---

## Pytest Markers

Markers allow you to selectively run groups of tests. Use the `-m` flag to run tests with specific markers.

### Available Markers

#### Test Type Markers
```bash
# Run only smoke tests (critical functionality)
pytest -m smoke

# Run regression tests (full test suite)
pytest -m regression

# Run integration tests
pytest -m integration

# Run slow tests
pytest -m slow
```

#### Feature-Specific Markers
```bash
# Access request workflow tests
pytest -m access_request

# Erasure request workflow tests
pytest -m erasure_request

# Identity submission tests
pytest -m identity

# Cookie House application tests
pytest -m cookie_house

# Dashboard tests
pytest -m dashboard
```

#### Scenario Markers
```bash
# Happy path scenarios only
pytest -m happy_path

# Error and edge case scenarios
pytest -m error_case
```

#### Application-Specific Markers
```bash
# Health check tests
pytest -m health

# Page discovery tests
pytest -m discovery
```

### Combining Markers

```bash
# Run happy path tests for access requests
pytest -m "access_request and happy_path"

# Run all integration tests except slow ones
pytest -m "integration and not slow"

# Run smoke tests for either access or erasure requests
pytest -m "smoke and (access_request or erasure_request)"
```

### Marker Definitions

Markers are defined in `pytest.ini`:

```ini
markers =
    smoke: Smoke tests for critical functionality
    regression: Full regression test suite
    access_request: Tests for access request workflow
    erasure_request: Tests for erasure request workflow
    identity: Tests for identity submission
    happy_path: Happy path scenarios
    error_case: Error and edge case scenarios
    slow: Tests that take longer to execute
    discovery: Tests for page discovery and element verification
    cookie_house: Tests for Cookie House application
    integration: Integration tests across multiple services
    health: Health/availability checks for applications
    dashboard: Tests for Fides Dashboard functionality
```

### Using Markers in Test Code

```python
import pytest

@pytest.mark.smoke
@pytest.mark.access_request
def test_submit_access_request(page, base_url):
    """Smoke test for access request submission."""
    # Test implementation
    pass

@pytest.mark.integration
@pytest.mark.happy_path
class TestAccessRequestHappyPath:
    """Happy path tests for access requests."""

    def test_submit_with_all_fields(self, page, base_url):
        # Test implementation
        pass
```

---

## Environment Configuration

### Configuration File Structure

Configuration is managed via `config/environments.yml`:

```yaml
local:
  base_url: "http://localhost:3001"
  privacy_center_url: "http://localhost:3001"
  cookie_house_url: "http://localhost:3000"
  fides_dashboard_url: "http://localhost:8080/login"

  browser: "chromium"  # Options: chromium, firefox, webkit
  headless: false      # true = no UI, false = show browser
  slow_mo: 500         # Milliseconds delay between actions

  default_timeout: 30000      # 30 seconds
  navigation_timeout: 30000    # 30 seconds
  action_timeout: 10000        # 10 seconds
```

### Environment Variables

Credentials should be set via environment variables or `.env` file:

```bash
# Create .env file in project root
FIDES_USERNAME=your_email@example.com
FIDES_PASSWORD=your_password
```

Or export directly:
```bash
export FIDES_USERNAME=your_email@example.com
export FIDES_PASSWORD=your_password
pytest --env=dev
```

---

## Headless Mode

### What is Headless Mode?

Headless mode runs browser tests without displaying the browser UI. This is useful for:
- CI/CD pipelines
- Faster test execution
- Running tests on servers without displays
- Production environments

### Configuring Headless Mode

**Method 1: Via Environment Configuration (Recommended)**

Edit `config/environments.yml`:

```yaml
local:
  headless: true  # Enable headless mode

dev:
  headless: true  # Enable for dev

prod:
  headless: true  # Already enabled by default
```

**Method 2: Programmatically in conftest.py**

You can override headless setting in `tests/conftest.py`:

```python
@pytest.fixture(scope="session")
def browser_type_launch_args(environment):
    """Configure browser launch arguments."""
    return {
        "headless": True,  # Force headless mode
        "slow_mo": environment.slow_mo,
        "args": [
            "--disable-blink-features=AutomationControlled",
        ]
    }
```

### When to Use Headless Mode

✅ **Use headless mode for:**
- CI/CD automated testing
- Production test runs
- Performance testing
- Server environments

❌ **Don't use headless mode for:**
- Debugging test failures
- Developing new tests
- Investigating UI issues
- Recording test execution videos

---

## Common Test Commands

### Running Specific Test Suites

```bash
# Run all E2E tests
pytest tests/testse2e/

# Run all integration tests
pytest tests/testsintegration/

# Run all security tests
pytest tests/testssecurity/

# Run all unit/smoke tests
pytest tests/testsunit/
```

### Test Filtering

```bash
# Run tests matching name pattern
pytest -k "access_request"

# Run tests NOT matching pattern
pytest -k "not slow"

# Run tests by marker
pytest -m smoke

# Combine filters
pytest -k "access" -m "happy_path"
```

### Verbose Output

```bash
# Verbose output (-v)
pytest -v

# More verbose output (-vv)
pytest -vv

# Show print statements and logs
pytest -s

# Show local variables on failure
pytest -l
```

### Parallel Execution

```bash
# Run tests in parallel (requires pytest-xdist)
pytest -n auto  # Use all CPU cores
pytest -n 4     # Use 4 workers
```

### Stop on First Failure

```bash
# Stop after first failure
pytest -x

# Stop after 3 failures
pytest --maxfail=3
```

### Rerun Failed Tests

```bash
# Run only tests that failed in last run
pytest --lf  # last-failed

# Run failed tests first, then others
pytest --ff  # failed-first
```

### Generate Reports

```bash
# HTML report (default location: reports/report.html)
pytest --html=reports/report.html --self-contained-html

# JUnit XML report (for CI systems)
pytest --junitxml=reports/junit.xml

# Coverage report
pytest --cov=. --cov-report=html
```

---

## Fixtures

### Available Fixtures

The test suite provides several fixtures for test setup:

#### Browser Fixtures
- `browser` - Playwright browser instance (session-scoped)
- `context` - Browser context (function-scoped, fresh per test)
- `page` - Browser page object (function-scoped)

#### Environment Fixtures
- `environment` - Environment configuration object
- `base_url` - Privacy Center URL (default)
- `privacy_center_url` - Privacy Center URL
- `cookie_house_url` - Cookie House (Test Customer Site) URL
- `fides_dashboard_url` - Fides Dashboard URL

#### Test Data Fixtures
- `test_user_data` - Generated user data (email, name, address, etc.)
- `test_data_generator` - Data generator instance for custom data

### Using Fixtures

```python
def test_example(page: Page, base_url: str, test_user_data: dict):
    """Example test using multiple fixtures."""
    # Navigate to base URL
    page.goto(base_url)

    # Use test data
    page.fill("input[name='email']", test_user_data['email'])
    page.fill("input[name='name']", test_user_data['first_name'])

    # Perform assertions
    assert page.is_visible("button[type='submit']")
```

### Custom Fixtures

Add custom fixtures to `tests/conftest.py`:

```python
@pytest.fixture(scope="function")
def authenticated_page(page: Page, fides_dashboard_url: str):
    """Fixture that provides an authenticated page."""
    page.goto(fides_dashboard_url)
    # Perform login
    # ...
    return page
```

---

## Test Execution Examples

### Quick Smoke Test
```bash
# Run critical smoke tests only
pytest -m smoke -v
```

### Full Regression Suite
```bash
# Run all tests with detailed output
pytest -v --html=reports/regression.html
```

### Debug Specific Test
```bash
# Run single test with browser visible and logs
pytest tests/testsintegration/test_access_request.py::TestAccessRequestHappyPath::test_submit_access_request -s -v
```

### CI/CD Pipeline
```bash
# Headless, parallel, with reports
pytest --env=dev -n auto --html=reports/ci-report.html --junitxml=reports/junit.xml
```

### Security Testing
```bash
# Run all security tests
pytest tests/testssecurity/ -v --html=reports/security-report.html
```

---

## Best Practices

1. **Use markers** to organize and categorize tests
2. **Run smoke tests frequently** during development
3. **Use headless mode in CI/CD** for faster execution
4. **Keep local tests visible** (headless: false) for debugging
5. **Use environment variables** for credentials
6. **Run full regression** before major releases
7. **Review test reports** for patterns in failures
8. **Keep test data isolated** using unique emails/data per test

---

## Troubleshooting

### Tests Fail with "option names already added"
**Solution**: Remove duplicate conftest.py files in subdirectories. Only keep `tests/conftest.py`.

### Browser doesn't close after tests
**Solution**: Ensure proper fixture cleanup in conftest.py or use pytest's teardown.

### Tests timeout frequently
**Solution**: Increase timeouts in `config/environments.yml` or check for networkidle issues.

### Can't find fixtures
**Solution**: Ensure `tests/conftest.py` exists and fixtures are properly defined.

### Headless mode not working
**Solution**: Check `config/environments.yml` and verify `headless: true` is set for your environment.

---

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Playwright Python Documentation](https://playwright.dev/python/)
- [Project Setup Guide](SETUP_GUIDE.md)
- [Test Coverage Analysis](TEST_COVERAGE_ANALYSIS.md)
