# SDET Take-Home Test Suite - Comprehensive Documentation

Comprehensive test automation framework for Fides Privacy Center, Cookie House, and Dashboard applications using Pytest and Playwright.

**Status:** ✅ Framework Complete | ⚠️ Dashboard Login Tests Failing | ✅ ~40% Test Coverage Achieved

## Table of Contents
- [Overview](#overview)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running Tests](#running-tests)
- [Test Coverage](#test-coverage)
- [Reporting](#reporting)
- [Troubleshooting](#troubleshooting)

## Overview

This framework provides automated testing for the Fides DSR (Data Subject Request) workflow, covering:
- Identity submission to Cookie House application
- Access request submission and approval
- Erasure request submission and approval
- CSR (Customer Service Representative) workflows
- Data package download verification

**Key Features:**
- Page Object Model (POM) design pattern
- Multi-environment support (local, dev, prod)
- Non-headless mode by default for debugging
- Comprehensive logging and reporting
- Configurable via YAML
- Test data generation with Faker
- Screenshot capture on test failure
- Video recording support
- Parallel execution capability

## Project Structure

```
SDET-takehome/
├── config/
│   ├── __init__.py
│   ├── config.py              # Configuration manager
│   └── environments.yml       # Environment-specific settings
├── pages/
│   ├── __init__.py
│   ├── base_page.py          # Base page object with common methods
│   ├── cookie_house_page.py  # Cookie House application page object
│   ├── privacy_center_page.py # Privacy Center page object
│   └── fides_dashboard_page.py # Fides Dashboard page object
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Pytest fixtures and configuration
│   ├── test_identity_submission.py
│   ├── test_access_request.py
│   └── test_erasure_request.py
├── utils/
│   ├── __init__.py
│   ├── logger.py             # Custom logging utilities
│   ├── test_data.py          # Test data generation
│   └── helpers.py            # Helper utilities
├── reports/                   # Test reports and artifacts (generated)
├── .gitignore
├── pytest.ini                # Pytest configuration
├── requirements.txt          # Python dependencies
├── README.md                 # Original challenge README
└── README_TESTING.md         # This file
```

## Prerequisites

- **Python**: 3.8 or higher
- **pip**: Python package installer
- **Git**: Version control
- **Operating System**: Windows, macOS, or Linux

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd SDET-takehome
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate

# On macOS/Linux:
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers

```bash
playwright install
```

This will download Chromium, Firefox, and WebKit browsers.

## Configuration

### Environment Configuration

Edit `config/environments.yml` to configure different test environments:

```yaml
local:
  cookie_house_url: "http://localhost:3000"
  privacy_center_url: "http://localhost:3000/privacy-center"
  fides_dashboard_url: "http://localhost:3000/admin"
  headless: false
  slow_mo: 500

dev:
  cookie_house_url: "https://cookiehouse-fides-interview-b9f2.fides-staging.ethyca.com"
  privacy_center_url: "https://privacy-fides-interview-b9f2.fides-staging.ethyca.com"
  fides_dashboard_url: "https://fides-interview-b9f2.fides-staging.ethyca.com"
  headless: false
  slow_mo: 300
```

### Credentials Configuration

For tests requiring authentication (Fides Dashboard), set environment variables:

**Option 1: Environment Variables**

```bash
# On Windows:
set FIDES_USERNAME=your_email@example.com
set FIDES_PASSWORD=your_password

# On macOS/Linux:
export FIDES_USERNAME=your_email@example.com
export FIDES_PASSWORD=your_password
```

**Option 2: .env File**

Create a `.env` file in the project root:

```env
FIDES_USERNAME=your_email@example.com
FIDES_PASSWORD=your_password
```

⚠️ **Important**: Never commit credentials to version control!

## Running Tests

### Basic Test Execution

```bash
# Run all tests in local environment (default)
pytest

# Run tests in dev environment
pytest --env=dev

# Run tests in prod environment
pytest --env=prod
```

### Run Specific Test Files

```bash
# Run only identity submission tests
pytest tests/test_identity_submission.py

# Run only access request tests
pytest tests/test_access_request.py

# Run only erasure request tests
pytest tests/test_erasure_request.py
```

### Run Tests by Markers

```bash
# Run smoke tests only
pytest -m smoke

# Run happy path tests
pytest -m happy_path

# Run error case tests
pytest -m error_case

# Run access request tests
pytest -m access_request

# Run erasure request tests
pytest -m erasure_request

# Run identity tests
pytest -m identity
```

### Run Tests in Headless Mode

```bash
# Run tests in headless mode
pytest --headless

# Run specific environment in headless mode
pytest --env=dev --headless
```

### Run Tests with Different Browsers

```bash
# Run with Firefox
pytest --browser=firefox

# Run with WebKit (Safari)
pytest --browser=webkit
```

### Run Tests in Parallel (Optional)

**Note:** Tests run sequentially by default for more stable execution and easier debugging. However, parallel execution is supported for faster test runs when needed.

To enable parallel execution:

**Option 1: Command Line (Temporary)**
```bash
# Run tests in parallel using all available CPU cores
pytest -n auto

# Run with specific number of workers
pytest -n 4
```

**Option 2: Configuration File (Permanent)**

Edit `pytest.ini` and uncomment the parallel execution line:
```ini
# Change this:
# addopts = -n auto
addopts =

# To this:
addopts = -n auto
```

**Benefits of Parallel Execution:**
- 3-5x faster test execution
- Better resource utilization
- Ideal for CI/CD pipelines

**Considerations:**
- May complicate debugging when tests fail
- Requires pytest-xdist package (already included in requirements.txt)
- Some tests with shared state may need isolation fixes

### Verbose Output

```bash
# Run with verbose output
pytest -v

# Run with very verbose output (shows all logs)
pytest -vv
```

## Test Coverage

### Acceptance Criteria Coverage

| Acceptance Criteria | Test File | Test Cases |
|---------------------|-----------|------------|
| User can submit identity to Cookie House | `test_identity_submission.py` | ✅ 8+ tests |
| User can submit identity for DSR to Privacy Center | `test_access_request.py`, `test_erasure_request.py` | ✅ 12+ tests |
| CSR can approve DSR requests through Fides UI | `test_access_request.py`, `test_erasure_request.py` | ✅ 4+ tests |
| Download package is returned with user information | `test_access_request.py` | ✅ 1 test (skipped, needs integration) |
| Users can submit erasure requests | `test_erasure_request.py` | ✅ 8+ tests |
| CSR can approve erasure requests | `test_erasure_request.py` | ✅ 2+ tests |

### Test Scenarios

**Identity Submission:**
- ✅ Submit with all fields
- ✅ Submit with required fields only
- ✅ Form loading verification
- ✅ Invalid email validation
- ✅ Empty required fields validation
- ✅ Boundary test cases

**Access Requests:**
- ✅ Submit access request
- ✅ Submit with minimal data
- ✅ CSR approval workflow
- ✅ Download package (integration test)
- ✅ Invalid email validation
- ✅ Empty email validation

**Erasure Requests:**
- ✅ Submit erasure request
- ✅ Submit with minimal data
- ✅ Submit with description
- ✅ CSR approval workflow
- ✅ Data erasure verification (integration test)
- ✅ Invalid email validation
- ✅ Multiple requests for same email
- ✅ Cancel request form

## Reporting

### HTML Reports

Test execution generates an HTML report at `reports/report.html`:

```bash
# Run tests and view report
pytest
# Open reports/report.html in browser
```

### Logs

Detailed logs are saved in:
- `reports/test_execution.log` - Detailed test execution log
- Console output with timestamps and log levels

### Screenshots

Failed tests automatically capture screenshots:
- Location: `reports/screenshots/`
- Format: `{test_name}_failure.png`

### Videos

Test execution videos (if enabled):
- Location: `reports/videos/`
- Recorded only on failure (configurable)

### Traces

Playwright traces for debugging:
- Location: `reports/traces/`
- View with: `playwright show-trace reports/traces/trace.zip`

## Troubleshooting

### Common Issues

**Issue: Tests fail with "Target page, context or browser has been closed"**
- **Solution**: Check if browser is crashing. Try running with `--headed` flag or increase timeouts.

**Issue: Element not found**
- **Solution**: Locators in page objects need to be updated based on actual application structure. Inspect the application and update selectors in `pages/*.py` files.

**Issue: Tests skip with "Fides credentials not configured"**
- **Solution**: Set `FIDES_USERNAME` and `FIDES_PASSWORD` environment variables.

**Issue: "ModuleNotFoundError"**
- **Solution**: Ensure virtual environment is activated and all dependencies are installed:
  ```bash
  pip install -r requirements.txt
  ```

**Issue: Playwright browsers not found**
- **Solution**: Install Playwright browsers:
  ```bash
  playwright install
  ```

**Issue: Tests timeout**
- **Solution**: Increase timeouts in `config/environments.yml`:
  ```yaml
  default_timeout: 60000  # 60 seconds
  navigation_timeout: 60000
  ```

### Debugging Tests

**Run single test with full logging:**
```bash
pytest tests/test_identity_submission.py::TestIdentitySubmissionHappyPath::test_submit_identity_with_all_fields -vv --capture=no
```

**Run with Playwright Inspector:**
```bash
PWDEBUG=1 pytest tests/test_identity_submission.py -k test_submit_identity_with_all_fields
```

**Run with screenshots on all tests:**
```bash
pytest --screenshot=on
```

### Updating Locators

The framework uses placeholder locators that need to be updated based on the actual application:

1. Open the application in a browser
2. Inspect elements using browser DevTools
3. Update locators in corresponding page objects:
   - `pages/cookie_house_page.py`
   - `pages/privacy_center_page.py`
   - `pages/fides_dashboard_page.py`

## Best Practices

1. **Always run tests locally first** before pushing to CI/CD
2. **Update locators** after inspecting actual application
3. **Keep credentials secure** - never commit to git
4. **Use markers** to organize and run specific test suites
5. **Review logs and screenshots** for failed tests
6. **Run smoke tests** before full regression suite
7. **Keep test data unique** using timestamp-based emails

## Next Steps

1. **Update Locators**: Inspect the actual applications and update element selectors
2. **Set Credentials**: Configure Fides Dashboard login credentials
3. **Run Smoke Tests**: Execute smoke tests first to verify basic functionality
4. **Execute Full Suite**: Run complete test suite
5. **Review Results**: Analyze reports, logs, and screenshots
6. **Iterate**: Update tests based on findings and application behavior

## Support

For questions or issues:
1. Check this documentation
2. Review test logs in `reports/`
3. Check screenshots in `reports/screenshots/`
4. Review Playwright traces with `playwright show-trace`

## License

This project is part of the Ethyca SDET Technical Challenge.
