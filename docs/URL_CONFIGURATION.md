# URL Configuration Guide

## Overview
This document explains how to configure and use URLs for testing across different environments.

## Application URLs

### Local Environment (Docker)
```
Privacy Center:    http://localhost:3001
Cookie House:      http://localhost:3000
Fides Dashboard:   http://localhost:8080 (adjust if different)
```

### Dev Environment (Staging)
```
Privacy Center:    https://privacy-fides-interview-b9f2.fides-staging.ethyca.com
Cookie House:      https://cookiehouse-fides-interview-b9f2.fides-staging.ethyca.com
Fides Dashboard:   https://fides-interview-b9f2.fides-staging.ethyca.com
```

## Configuration Files

### 1. environments.yml
Location: `config/environments.yml`

Each environment defines four URL properties:
- `base_url` - Default URL (Privacy Center)
- `privacy_center_url` - Privacy Center application
- `cookie_house_url` - Test Customer Site (Cookie House)
- `fides_dashboard_url` - Fides Cloud Dashboard

Example:
```yaml
dev:
  base_url: "https://privacy-fides-interview-b9f2.fides-staging.ethyca.com"
  privacy_center_url: "https://privacy-fides-interview-b9f2.fides-staging.ethyca.com"
  cookie_house_url: "https://cookiehouse-fides-interview-b9f2.fides-staging.ethyca.com"
  fides_dashboard_url: "https://fides-interview-b9f2.fides-staging.ethyca.com"
```

### 2. config.py
Location: `config/config.py`

Provides type-safe property access to URLs:
```python
config = get_config('dev')
privacy_center = config.privacy_center_url  # Type-safe access
cookie_house = config.cookie_house_url
dashboard = config.fides_dashboard_url
```

### 3. conftest.py (Fixtures)
Location: `tests/conftest.py`

Provides pytest fixtures for URL injection into tests:
```python
@pytest.fixture(scope="session")
def base_url(environment):
    """Get Privacy Center URL (default)."""
    return environment.base_url

@pytest.fixture(scope="session")
def privacy_center_url(environment):
    """Get Privacy Center URL."""
    return environment.privacy_center_url

@pytest.fixture(scope="session")
def cookie_house_url(environment):
    """Get Cookie House URL."""
    return environment.cookie_house_url

@pytest.fixture(scope="session")
def fides_dashboard_url(environment):
    """Get Fides Dashboard URL."""
    return environment.fides_dashboard_url
```

## Using URLs in Tests

### Method 1: Using base_url (Privacy Center default)
```python
def test_privacy_center(page: Page, base_url: str):
    page.goto(base_url)  # Goes to Privacy Center
    # Test privacy center functionality
```

### Method 2: Using specific URL fixtures
```python
def test_cookie_house(page: Page, cookie_house_url: str):
    page.goto(cookie_house_url)  # Goes to Cookie House
    # Test cookie house functionality

def test_dashboard(page: Page, fides_dashboard_url: str):
    page.goto(fides_dashboard_url)  # Goes to Dashboard
    # Test dashboard functionality
```

### Method 3: Integration tests across applications
```python
def test_data_flow(
    page: Page,
    cookie_house_url: str,
    privacy_center_url: str
):
    # Step 1: Submit to Cookie House
    page.goto(cookie_house_url)
    # ... submit identity

    # Step 2: Access via Privacy Center
    page.goto(privacy_center_url)
    # ... request access
```

## Running Tests

### Against Local Environment (Default)
```bash
# Run all tests against local Docker
pytest tests/ -v

# Run specific test file
pytest tests/test_cookie_house.py -v

# Run specific test
pytest tests/test_page_discovery.py::TestPrivacyCenterPageElements::test_privacy_center_page_is_live -v
```

### Against Dev Environment
```bash
# Run all tests against dev
pytest tests/ -v --env=dev

# Run specific test file against dev
pytest tests/test_cookie_house.py -v --env=dev

# Run Privacy Center tests against dev
pytest tests/test_page_discovery.py::TestPrivacyCenterPageElements -v --env=dev

# Run smoke tests against dev
pytest tests/ -v --env=dev -m smoke
```

### Against Production (When Available)
```bash
# Run tests against production
pytest tests/ -v --env=prod

# Run only smoke tests in production
pytest tests/ -v --env=prod -m smoke
```

## URL Mapping Table

| Application | Purpose | Local | Dev (Staging) |
|-------------|---------|-------|---------------|
| **Privacy Center** | DSR portal where users request access, erasure, or manage consent | http://localhost:3001 | https://privacy-fides-interview-b9f2.fides-staging.ethyca.com |
| **Cookie House** | Test customer site where users submit their identity | http://localhost:3000 | https://cookiehouse-fides-interview-b9f2.fides-staging.ethyca.com |
| **Fides Dashboard** | Admin dashboard for CSR to approve/manage DSR requests | http://localhost:8080 | https://fides-interview-b9f2.fides-staging.ethyca.com |

## Application Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER WORKFLOW                              │
└─────────────────────────────────────────────────────────────────┘

Step 1: User submits identity to Cookie House
   └─> Cookie House (Test Customer Site)
       └─> User provides: email, name, etc.
       └─> Data stored in Fides system

Step 2: User requests data access via Privacy Center
   └─> Privacy Center
       └─> User clicks "Access your data"
       └─> Submits access request with email
       └─> Request queued for CSR approval

Step 3: CSR approves request in Fides Dashboard
   └─> Fides Dashboard
       └─> CSR logs in
       └─> Reviews pending requests
       └─> Approves access request
       └─> System generates data package

Step 4: User downloads data package
   └─> Privacy Center (or email notification)
       └─> User receives download link
       └─> Downloads ZIP with their data
```

## Test Coverage by Application

### Privacy Center Tests
- `test_page_discovery.py::TestPrivacyCenterPageElements` - Element verification
- `test_access_request.py` - Access request workflows
- `test_erasure_request.py` - Erasure request workflows
- Integration tests - Access submitted data

**Fixture Used**: `base_url` or `privacy_center_url`

### Cookie House Tests
- `test_page_discovery.py::TestCookieHouseAvailability` - Availability check
- `test_cookie_house.py::TestCookieHouseIdentitySubmission` - Form submission
- Integration tests - Submit and verify

**Fixture Used**: `cookie_house_url`

### Fides Dashboard Tests
- *(To be implemented)* - CSR login
- *(To be implemented)* - Request approval
- *(To be implemented)* - Request management

**Fixture Used**: `fides_dashboard_url`

## Environment Variables

For sensitive credentials, use environment variables:

```bash
# Set credentials for dev environment
export FIDES_USERNAME="your_email@example.com"
export FIDES_PASSWORD="your_password"

# Run tests
pytest tests/ -v --env=dev
```

Or create a `.env` file:
```
FIDES_USERNAME=your_email@example.com
FIDES_PASSWORD=your_password
```

## Best Practices

### 1. Use Fixtures, Not Hardcoded URLs
✅ **Good**:
```python
def test_something(page: Page, cookie_house_url: str):
    page.goto(cookie_house_url)
```

❌ **Bad**:
```python
def test_something(page: Page):
    page.goto("http://localhost:3000")  # Hardcoded!
```

### 2. Choose the Right Fixture
- Use `base_url` for Privacy Center tests (it's the default)
- Use `cookie_house_url` for Cookie House tests
- Use `fides_dashboard_url` for Dashboard tests
- Use multiple fixtures for integration tests

### 3. Document URL Changes
When URLs change, update:
1. `config/environments.yml` - URL definitions
2. This documentation - URL references
3. `AI_DEVELOPMENT_DIARY.md` - Change history

### 4. Test Locally First
Always test against local Docker before running against dev:
```bash
# Local test first
pytest tests/test_cookie_house.py -v

# Then dev
pytest tests/test_cookie_house.py -v --env=dev
```

## Troubleshooting

### URLs Not Resolving
**Problem**: Tests fail with connection errors

**Solutions**:
1. Verify Docker containers are running (local)
2. Check network connectivity (dev)
3. Verify URLs are correct in `environments.yml`
4. Check DNS resolution for dev URLs

### Wrong Environment
**Problem**: Tests run against wrong environment

**Solution**: Always specify `--env` flag explicitly
```bash
pytest tests/ -v --env=dev  # Explicit is better
```

### Credential Issues
**Problem**: Dashboard tests fail with authentication errors

**Solutions**:
1. Verify `FIDES_USERNAME` and `FIDES_PASSWORD` environment variables
2. Check `.env` file exists and has correct credentials
3. Ensure credentials are valid for the environment

## Summary

- ✅ Three applications, three URL properties
- ✅ Environment-based configuration via `--env` flag
- ✅ Type-safe access via config properties
- ✅ Fixture-based injection in tests
- ✅ Easy to switch between local and dev
- ✅ Ready for production when available

---

*Maintained by: SDET Team*
