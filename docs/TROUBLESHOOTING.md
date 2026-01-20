# Test Troubleshooting Guide

## Common Test Issues and Solutions

### 1. Dashboard Login Tests Failing - "Already Logged In"

**Symptom:**
```
AssertionError: Username field should be present
```

**Root Cause:**
The Fides Dashboard has an active session from a previous login. When tests navigate to `/login`, they're redirected to the dashboard home page.

**Solution Applied:** ✅
Tests now clear browser session data (cookies, localStorage, sessionStorage) before attempting login. This ensures a clean state for each test.

**The Fix:**
```python
# Navigate to page first
page.goto(fides_dashboard_url)
page.wait_for_load_state("domcontentloaded")

# Clear cookies and storage
page.context.clear_cookies()
try:
    page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
except Exception:
    pass  # Storage may not be accessible

# Reload to apply changes
page.reload()
page.wait_for_load_state("domcontentloaded")
```

**Files Updated:**
- `tests/testsunit/test_dashboard_login.py` - All 3 test methods now clear session before login

**Manual Workaround:**
```bash
# Run tests with --headed to see what's happening
pytest tests/testsunit/test_dashboard_login.py --headed

# Run tests that don't require fresh login state
pytest -m "smoke and not dashboard"
```

---

### 1a. SecurityError When Clearing Browser Storage

**Symptom:**
```
playwright._impl._errors.Error: Page.evaluate: SecurityError:
Failed to read the 'localStorage' property from 'Window': Access is denied for this document.
```

**Root Cause:**
Attempting to access localStorage/sessionStorage on `about:blank` page before navigating to actual URL. Browser security restrictions prevent storage access without a valid origin.

**Solution:** ✅
Always navigate to the target page BEFORE attempting to clear storage:

```python
# WRONG - Will fail with SecurityError
page.context.clear_cookies()
page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")  # ERROR!
page.goto(url)

# CORRECT - Navigate first, then clear
page.goto(url)
page.wait_for_load_state("domcontentloaded")
page.context.clear_cookies()
try:
    page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
except Exception:
    pass  # Wrap in try-except as some pages may restrict storage
page.reload()  # Reload to apply changes
```

---

### 2. Tests Timing Out or Running Slowly

**Symptom:**
```
TimeoutError: Timeout 30000ms exceeded
```

**Solutions:**

**A. Reduce timeouts in config/environments.yml:**
```yaml
local:
  default_timeout: 15000  # Reduced from 30000
  navigation_timeout: 20000
  action_timeout: 5000
```

**B. Use parallel execution:**
```bash
pip install pytest-xdist
pytest -n auto  # 3-5x faster
```

**C. Run only smoke tests:**
```bash
pytest -m smoke  # ~30 seconds instead of minutes
```

---

### 3. Application Not Running

**Symptom:**
```
playwright._impl._errors.Error: net::ERR_CONNECTION_REFUSED
```

**Solution:**
Verify all applications are running locally:

```bash
# Check if services are running
curl http://localhost:3001  # Privacy Center
curl http://localhost:3000  # Cookie House
curl http://localhost:8080  # Fides Dashboard

# If not running, start them according to your setup
```

**For this project specifically:**
- Privacy Center: http://localhost:3001
- Cookie House: http://localhost:3000
- Fides Dashboard: http://localhost:8080

---

### 4. Element Not Found Errors

**Symptom:**
```
AssertionError: 'Access your data' card should be visible
```

**Solutions:**

**A. Check if page structure changed:**
```python
# Add debugging
page.screenshot(path="debug.png")
print(page.content())
```

**B. Use more flexible selectors:**
```python
# Instead of exact text match
page.locator("text=Access")  # Partial match
page.locator("[data-testid='access-button']")  # Test ID
```

**C. Add wait for element:**
```python
page.wait_for_selector("button:has-text('Access')", state="visible", timeout=10000)
```

---

### 5. Parallel Test Failures

**Symptom:**
Tests pass individually but fail when run in parallel with `-n auto`

**Common Causes:**
1. **Shared state** - Tests modifying same data
2. **Port conflicts** - Multiple browsers on same port
3. **Race conditions** - Tests depending on order

**Solutions:**

**A. Mark tests that can't run in parallel:**
```python
@pytest.mark.serial  # Run serially
def test_that_modifies_shared_state():
    pass
```

**B. Use unique test data per test:**
```python
# Already implemented in test_data.py
generator = get_test_data_generator()
user_data = generator.generate_user_data()  # Unique email each time
```

**C. Reduce parallelism:**
```bash
pytest -n 2  # Use only 2 workers instead of auto
```

---

### 6. Screenshot/Video Artifacts Missing

**Symptom:**
No screenshots saved on test failure

**Check:**
1. `config/environments.yml` has correct settings:
```yaml
global:
  screenshot_on_failure: true
  video_on_failure: true  # Set to false for speed
```

2. Reports directory exists:
```bash
mkdir -p reports/screenshots
mkdir -p reports/videos
```

3. Permissions are correct (Windows):
```powershell
# Check folder permissions
icacls reports
```

---

### 7. Import Errors

**Symptom:**
```
ModuleNotFoundError: No module named 'playwright'
```

**Solutions:**

**A. Verify virtual environment activated:**
```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

**B. Reinstall dependencies:**
```bash
pip install -r requirements.txt
playwright install chromium
```

**C. Check Python path:**
```bash
which python  # Should point to .venv
python --version  # Should be 3.8+
```

---

### 8. Ruff Linting Errors

**Symptom:**
```
ruff check .
Found 26 errors
```

**Solution:**
```bash
# Auto-fix most issues
ruff check . --fix

# Show only errors (not warnings)
ruff check . --select E,F

# Ignore specific rules
ruff check . --ignore E501
```

**Common fixes needed:**
- `Dict` → `dict` (modern Python 3.9+ syntax)
- Add `Optional[T]` for parameters with `None` default
- Replace `assert False` with `pytest.fail()`

---

### 9. Pre-commit Hooks Failing

**Symptom:**
```
pre-commit hook 'ruff' failed
```

**Solutions:**

**A. Run hooks manually:**
```bash
pre-commit run --all-files
```

**B. Skip hooks temporarily (use sparingly):**
```bash
git commit --no-verify -m "message"
```

**C. Update pre-commit:**
```bash
pre-commit autoupdate
pre-commit install
```

---

### 10. Test Discovery Issues

**Symptom:**
```
no tests ran in 0.01s
```

**Solutions:**

**A. Check test file naming:**
- Files must start with `test_*`
- Classes must start with `Test*`
- Functions must start with `test_*`

**B. Verify testpaths in pytest.ini:**
```ini
testpaths = testse2e testsintegration testssecurity testsunit tests
```

**C. Run with verbose discovery:**
```bash
pytest --collect-only  # Show what tests would run
pytest -v              # Verbose output
```

---

## Quick Diagnostics

### Run System Check
```bash
# 1. Check Python version
python --version

# 2. Check packages installed
pip check
pip list | grep -E "pytest|playwright|faker"

# 3. Check Playwright browsers
playwright --version

# 4. Verify applications running
curl -I http://localhost:3001
curl -I http://localhost:3000
curl -I http://localhost:8080

# 5. Run single test to verify setup
pytest tests/testsunit/test_application_health.py::TestPrivacyCenterHealth::test_privacy_center_is_accessible -v
```

### Debug Test Failures
```bash
# Run with maximum verbosity
pytest tests/failing_test.py -vv --tb=long

# Run with Playwright debug mode
PWDEBUG=1 pytest tests/failing_test.py

# Run headed (see browser)
pytest tests/failing_test.py --headed

# Run with screenshots
pytest tests/failing_test.py --screenshot=on

# Check test duration
pytest tests/ --durations=10
```

---

## Getting Help

### Check Documentation
1. [SETUP_GUIDE.md](SETUP_GUIDE.md) - Initial setup
2. [PYTEST_GUIDE.md](PYTEST_GUIDE.md) - Running tests
3. [TEST_PERFORMANCE.md](TEST_PERFORMANCE.md) - Speed optimization
4. [DEPENDENCIES_VERIFICATION.md](DEPENDENCIES_VERIFICATION.md) - Package issues

### Gather Debug Info
When reporting issues, include:

```bash
# System info
python --version
pip freeze > installed_packages.txt

# Test output
pytest tests/failing_test.py -vv --tb=short > test_output.txt 2>&1

# Screenshot (if test failed)
# Check reports/screenshots/

# Logs
# Check reports/test_execution.log
```

### Common Log Locations
- Test execution logs: `reports/test_execution.log`
- Screenshots: `reports/screenshots/`
- Videos: `reports/videos/`
- HTML report: `reports/report.html`
- Traces: `reports/traces/`

---

## Environment-Specific Issues

### Local Environment
- **Issue:** Services not running
- **Fix:** Start all three applications before running tests

### Dev Environment
- **Issue:** Slower response times
- **Fix:** Increase timeouts in `config/environments.yml`

### Production Environment
- **Issue:** Tests marked as skipped
- **Fix:** Remove `@pytest.mark.skip` when prod is ready

---

## Prevention Best Practices

### Before Committing
```bash
# Run pre-commit checks
pre-commit run --all-files

# Run ruff
ruff check .

# Run smoke tests
pytest -m smoke
```

### Before Merging PR
```bash
# Run full test suite
pytest -n auto

# Check coverage
pytest --cov=. --cov-report=html

# Verify all environments (if available)
pytest --env=local
pytest --env=dev
```

### Regular Maintenance
```bash
# Update dependencies monthly
pip list --outdated
pip install --upgrade -r requirements.txt

# Update pre-commit hooks
pre-commit autoupdate

# Clean old artifacts
rm -rf reports/*.log
rm -rf reports/screenshots/*.png
```

---

## Still Stuck?

1. Check the screenshot in `reports/screenshots/` to see what the page actually looks like
2. Run the test with `--headed` to watch it execute
3. Add `page.pause()` in the test to debug interactively
4. Check `reports/test_execution.log` for detailed logs
5. Verify all applications are running and accessible

**Logs show the exact issue - read them carefully!** 📋
