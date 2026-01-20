# Setup Guide - SDET Take-Home Project

## Prerequisites

- Python 3.13
- pip (Python package manager)
- Git
- Access to test environments (local Docker or dev staging)

## Installation Steps

### 1. Clone the Repository
```bash
git clone <repository-url>
cd SDET-takehome
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers
```bash
playwright install chromium
```

### 5. Install Pre-commit Hooks (Optional but Recommended)
```bash
pre-commit install
```

## Configuration

### Environment URLs

The project supports three environments configured in `config/environments.yml`:

#### Local (Docker)
```yaml
local:
  privacy_center_url: "http://localhost:3001"
  cookie_house_url: "http://localhost:3000"
  fides_dashboard_url: "http://localhost:8080/login"
```

#### Dev (Staging)
```yaml
dev:
  privacy_center_url: "https://privacy-fides-interview-b9f2.fides-staging.ethyca.com"
  cookie_house_url: "https://cookiehouse-fides-interview-b9f2.fides-staging.ethyca.com"
  fides_dashboard_url: "https://fides-interview-b9f2.fides-staging.ethyca.com/login"
```

#### Prod (Placeholder)
```yaml
prod:
  # URLs to be updated when production is available
  privacy_center_url: "https://privacy-prod.example.com"
  cookie_house_url: "https://cookiehouse-prod.example.com"
  fides_dashboard_url: "https://fides-prod.example.com/login"
```

### Credentials

For dashboard login tests, set environment variables:

```bash
# Windows
set FIDES_USERNAME=your_email@example.com
set FIDES_PASSWORD=your_password

# Linux/Mac
export FIDES_USERNAME="your_email@example.com"
export FIDES_PASSWORD="your_password"
```

Or create a `.env` file:
```
FIDES_USERNAME=your_email@example.com
FIDES_PASSWORD=your_password
```

## Running Tests

### All Tests (Local Environment)
```bash
pytest tests/ -v
```

### Health Checks for All Applications
```bash
# Local
pytest tests/test_application_health.py -v

# Dev
pytest tests/test_application_health.py -v --env=dev

# Prod (currently skipped)
pytest tests/test_application_health.py -v --env=prod
```

### By Application

#### Privacy Center Tests
```bash
# Local
pytest tests/test_page_discovery.py::TestPrivacyCenterPageElements -v

# Dev
pytest tests/test_page_discovery.py::TestPrivacyCenterPageElements -v --env=dev
```

#### Cookie House Tests
```bash
# Local
pytest tests/test_cookie_house.py -v

# Dev
pytest tests/test_cookie_house.py -v --env=dev
```

#### Fides Dashboard Tests
```bash
# Local
pytest tests/test_application_health.py::TestFidesDashboardHealth -v

# Dev
pytest tests/test_application_health.py::TestFidesDashboardHealth -v --env=dev
```

### By Test Markers

```bash
# Smoke tests only
pytest tests/ -v -m smoke

# Smoke tests in dev environment
pytest tests/ -v -m smoke --env=dev

# Health checks
pytest tests/ -v -m health

# Integration tests
pytest tests/ -v -m integration
```

## Code Quality

### Running Ruff

```bash
# Check for issues
ruff check .

# Check and auto-fix issues
ruff check --fix .

# Format code
ruff format .

# Check specific file
ruff check tests/test_cookie_house.py
```

### Pre-commit Hooks

Once installed, pre-commit hooks run automatically on `git commit`:

```bash
# Manually run all hooks
pre-commit run --all-files

# Run specific hook
pre-commit run ruff --all-files
```

## Project Structure

```
SDET-takehome/
├── config/
│   ├── config.py              # Configuration management
│   └── environments.yml       # Environment URLs and settings
├── tests/
│   ├── conftest.py            # Pytest fixtures
│   ├── test_application_health.py  # Health checks for all 3 apps
│   ├── test_page_discovery.py      # Privacy Center element tests
│   ├── test_cookie_house.py        # Cookie House tests
│   ├── test_access_request.py      # Access request workflows
│   ├── test_erasure_request.py     # Erasure request workflows
│   └── test_identity_submission.py # Identity submission tests
├── utils/
│   ├── logger.py              # Logging utilities
│   ├── test_data.py           # Test data generation
│   └── helpers.py             # Helper functions
├── .pre-commit-config.yaml    # Pre-commit hooks configuration
├── pyproject.toml             # Ruff and tool configuration
├── pytest.ini                 # Pytest configuration
├── requirements.txt           # Python dependencies
└── README.md                  # Project documentation
```

## Test Markers

- `smoke` - Smoke tests for critical functionality
- `health` - Health/availability checks
- `regression` - Full regression test suite
- `integration` - Integration tests across services
- `discovery` - Page discovery and element verification
- `cookie_house` - Cookie House specific tests
- `access_request` - Access request workflows
- `erasure_request` - Erasure request workflows
- `identity` - Identity submission tests
- `happy_path` - Happy path scenarios
- `error_case` - Error and edge cases
- `prod_placeholder` - Production placeholder tests (skipped)

## Troubleshooting

### Playwright Browsers Not Found
```bash
playwright install chromium
```

### Permission Errors on Windows
Run terminal as Administrator or approve permission prompts

### Import Errors
```bash
pip install -r requirements.txt
```

### Environment Variable Issues
Verify `.env` file exists or environment variables are set:
```bash
# Windows
echo %FIDES_USERNAME%

# Linux/Mac
echo $FIDES_USERNAME
```

### Port Already in Use (Local)
Check Docker containers are running on correct ports:
- Privacy Center: 3001
- Cookie House: 3000
- Fides Dashboard: 8080

## CI/CD Integration (Future)

Pre-commit hooks and ruff checks can be integrated into CI/CD:

```yaml
# GitHub Actions example
- name: Run Ruff
  run: ruff check .

- name: Run Tests
  run: pytest tests/ -v --env=dev -m smoke
```

## Development Workflow

1. Create feature branch
2. Write tests
3. Run ruff for code quality: `ruff check --fix .`
4. Run tests locally: `pytest tests/ -v`
5. Commit (pre-commit hooks run automatically)
6. Push and create PR
7. CI/CD runs tests in dev environment

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Playwright Documentation](https://playwright.dev/python/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Pre-commit Documentation](https://pre-commit.com/)

## Support

For questions or issues:
1. Check `AI_DEVELOPMENT_DIARY.md` for common problems
2. Review `PEP8_COMPLIANCE.md` for code standards
3. See `URL_CONFIGURATION.md` for environment setup

---
