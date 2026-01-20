# Test Performance Optimization Guide

## Quick Speed Improvements

### 1. Run Tests in Parallel (3-5x faster)
```bash
# Install pytest-xdist
pip install pytest-xdist

# Run with automatic CPU detection
pytest -n auto

# Run with specific number of workers
pytest -n 4
```

### 2. Run Only Smoke Tests (10x faster)
```bash
pytest -m smoke              # Critical tests only
pytest -m "smoke or health"  # Quick validation
```

### 3. Configuration Changes for Speed

#### A. Reduce slow_mo in config/environments.yml
```yaml
local:
  slow_mo: 0  # Change from 500 (saves 500ms per action)
```

#### B. Optimize timeouts in config/environments.yml
```yaml
local:
  default_timeout: 10000      # Reduce from 30000
  navigation_timeout: 15000   # Reduce from 30000
  action_timeout: 5000        # Reduce from 10000
```

#### C. Disable heavy recording for local runs
```yaml
global:
  video_on_failure: false     # Only enable in CI
  trace_on_failure: false     # Only enable in CI
  screenshot_on_failure: true # Keep this for debugging
```

### 4. Smart Test Execution

```bash
# Run failed tests first
pytest --ff

# Only rerun failed tests
pytest --lf

# Run specific test types
pytest -m "not slow"           # Skip slow tests
pytest tests/tests_unit/       # Unit tests only (fastest)
pytest tests/tests_integration/ # Integration tests
```

### 5. Performance Monitoring
```bash
# Show slowest 10 tests
pytest --durations=10

# Show all test durations
pytest --durations=0
```

## Code-Level Optimizations

### Replace Fixed Waits with Smart Waits

❌ **Slow (78 occurrences in codebase):**
```python
page.wait_for_timeout(2000)  # Always waits 2 seconds
```

✅ **Fast:**
```python
# Wait for specific condition
page.wait_for_load_state("domcontentloaded")
page.wait_for_selector("button", state="visible", timeout=5000)
page.wait_for_url("**/dashboard")

# Or use auto-waiting (Playwright waits automatically)
page.click("button")  # Automatically waits for button to be ready
```

### Reuse Browser Contexts
Instead of creating new contexts for each test, reuse when possible:

```python
@pytest.fixture(scope="session")  # Session scope instead of function
def shared_context(browser, browser_context_args):
    return browser.new_context(**browser_context_args)
```

## Test Execution Strategies by Environment

### Local Development (Fast Feedback)
```bash
# Quick smoke test (~30 seconds)
pytest -m smoke -n auto

# Fast unit tests only
pytest tests/tests_unit/ -n auto

# All tests optimized
pytest -n auto --timeout=60
```

### CI/CD Pipeline (Comprehensive)
```bash
# Full suite with retries
pytest -n auto --reruns 2 --reruns-delay 5

# Separate jobs for speed
pytest -m smoke  # Job 1: Smoke (gate)
pytest -m "not slow and not smoke"  # Job 2: Fast tests
pytest -m slow  # Job 3: Slow tests
```

## Expected Performance

| Test Type | Count | Current Time | Optimized Time | Speedup |
|-----------|-------|--------------|----------------|---------|
| Smoke tests | ~10 | 5 min | 30 sec | 10x |
| Unit tests | ~5 | 2 min | 20 sec | 6x |
| Integration tests | ~25 | 15 min | 3 min | 5x |
| E2E tests | ~10 | 10 min | 3 min | 3x |
| Security tests | ~15 | 8 min | 2 min | 4x |
| **Full Suite** | **~65** | **40 min** | **8-10 min** | **4-5x** |

## Troubleshooting Slow Tests

### Identify Slow Tests
```bash
# Show 20 slowest tests
pytest --durations=20

# Profile specific test
pytest tests/test_specific.py -vv --durations=0
```

### Common Causes
1. **Excessive wait_for_timeout** - Replace with condition-based waits
2. **High slow_mo value** - Set to 0 for tests
3. **Video recording** - Disable for local development
4. **Sequential execution** - Use `-n auto` for parallel
5. **Network waits** - Mock external services when possible
6. **Large page loads** - Use API calls for test data setup

## Continuous Improvement

### Monitor Test Duration Trends
```bash
# Run with timing and save results
pytest --durations=0 > test_timings.txt

# Compare before/after optimizations
diff test_timings_before.txt test_timings_after.txt
```

### Test Pyramid Best Practices
- 70% Unit Tests (milliseconds each)
- 20% Integration Tests (seconds each)
- 10% E2E Tests (seconds to minutes each)

### CI/CD Optimization
```yaml
# GitHub Actions example
jobs:
  test-smoke:
    runs-on: ubuntu-latest
    steps:
      - run: pytest -m smoke -n auto  # 1-2 min

  test-fast:
    needs: test-smoke
    runs-on: ubuntu-latest
    steps:
      - run: pytest -m "not slow" -n auto  # 5 min

  test-slow:
    needs: test-smoke
    runs-on: ubuntu-latest
    steps:
      - run: pytest -m slow -n 2  # 10 min
```

## Quick Reference

```bash
# Development workflow
pytest -m smoke -n auto              # Quick check (30s)
pytest --lf -n auto                  # Rerun failures (varies)
pytest tests/tests_unit/ -n auto    # Unit tests only (20s)

# Pre-commit
pytest -m "smoke or health" -n auto  # Essential tests (1min)

# Full validation
pytest -n auto                       # All tests (8-10min)

# CI/CD
pytest -n auto --reruns 2            # With retries (10-15min)
```
