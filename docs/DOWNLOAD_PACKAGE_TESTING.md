# Download Package Testing

## Overview

This document describes the testing approach for verifying download package functionality in the Fides DSR workflow. The download package test ensures that users can successfully download their personal data after a CSR approves their access request.

## Test Location

**File**: `tests/testse2e/test_e2e_integration.py`
**Test**: `test_download_data_package_after_approval`

## Workflow

The complete download package workflow consists of:

1. **User creates identity** in Cookie House
2. **User submits access request** in Privacy Center
3. **CSR approves request** in Dashboard
4. **Data package is generated** by Fides backend
5. **User receives download link** (via email or UI)
6. **User downloads package** and verifies contents

---

## Implementation: Option A (Current)

### Approach: Simulated Download Verification

**Status**: ✅ **IMPLEMENTED**

This approach tests the download functionality without requiring email integration. It verifies that:
- The complete approval workflow functions correctly
- Download links/buttons become available in the UI
- File downloads can be initiated
- Downloaded files are valid and non-empty

### How It Works

1. **Complete the approval workflow**: Identity creation → Access request → CSR approval
2. **Wait for data package generation**: Simulated delay (5 seconds)
3. **Locate download UI elements**: Search for download buttons/links in dashboard
4. **Initiate download**: Use Playwright's `expect_download()` to capture file
5. **Verify download properties**:
   - Filename is present
   - File format is valid (.zip, .json, .csv, .tar, .gz)
   - File size > 0 bytes
   - File can be saved successfully

### Advantages

✅ No external dependencies (email service)
✅ Fast execution
✅ Deterministic results
✅ Can run in CI/CD
✅ Tests core download functionality

### Limitations

⚠️ Does not test email delivery
⚠️ Does not verify email link format
⚠️ May not catch email-specific issues
⚠️ Assumes download link is accessible in UI

### Running the Test

```bash
# Run against dev environment (recommended)
pytest tests/testse2e/test_e2e_integration.py::TestEndToEndIntegration::test_download_data_package_after_approval --env=dev -v

# Run locally (if services are running)
pytest tests/testse2e/test_e2e_integration.py::TestEndToEndIntegration::test_download_data_package_after_approval -v
```

---

## Implementation: Option B (Future Enhancement)

### Approach: Full Email Integration Testing

**Status**: 📋 **PLANNED**

This approach tests the complete real-world workflow including email delivery and verification.

### Required Components

1. **Test Email Service Integration**
   - Options: Mailinator, Mailtrap, Temp-mail API, Gmail API, custom IMAP
   - Disposable email addresses for test isolation
   - Email parsing capability

2. **Email Verification Logic**
   - Poll email inbox for verification/download emails
   - Parse email content to extract download link
   - Handle email delays and retries

3. **Link Extraction & Navigation**
   - Extract download URL from email body/HTML
   - Navigate to download link via browser
   - Handle authentication tokens in URLs

4. **Download & Content Verification**
   - Download file from email link
   - Verify file integrity
   - Optional: Extract and validate package contents (JSON/CSV/ZIP)

### Implementation Plan

#### Step 1: Choose Email Service

**Recommended**: Mailinator API (free tier available)

```python
# Example: Mailinator integration
import requests

def get_latest_email(inbox_name: str, api_key: str):
    """Fetch latest email from Mailinator inbox."""
    url = f"https://mailinator.com/api/v2/domains/public/inboxes/{inbox_name}"
    headers = {"Authorization": api_key}
    response = requests.get(url, headers=headers)
    return response.json()

def extract_download_link(email_html: str) -> str:
    """Parse email HTML to extract download link."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(email_html, 'html.parser')

    # Find download link
    download_link = soup.find('a', href=re.compile(r'download|package'))
    return download_link['href'] if download_link else None
```

#### Step 2: Update Test Data Generation

```python
# Generate test email using mailinator domain
def generate_test_email():
    """Generate test email that works with Mailinator."""
    unique_id = fake.uuid4()[:8]
    return f"fides-test-{unique_id}@mailinator.com"
```

#### Step 3: Add Email Polling Logic

```python
def wait_for_email(inbox_name: str, timeout: int = 60):
    """Poll inbox until email arrives or timeout."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        emails = get_latest_email(inbox_name, API_KEY)
        if emails:
            return emails[0]
        time.sleep(5)  # Poll every 5 seconds
    raise TimeoutError("Email not received within timeout")
```

#### Step 4: Implement Full Test

```python
@pytest.mark.email_integration
@pytest.mark.slow
def test_download_package_with_email_verification(
    self,
    page: Page,
    cookie_house_url: str,
    privacy_center_url: str,
    fides_dashboard_url: str,
    environment
):
    """
    Test complete download workflow with email verification.

    Requires:
    - MAILINATOR_API_KEY environment variable
    - Access to test email service
    """
    # Step 1-3: Same as Option A (identity → request → approval)

    # Step 4: Wait for email with download link
    logger.info("=== STEP 4: Wait for email with download link ===")

    inbox_name = test_email.split('@')[0]
    email = wait_for_email(inbox_name, timeout=120)
    logger.info(f"✓ Received email: {email['subject']}")

    # Step 5: Extract download link
    download_link = extract_download_link(email['html'])
    assert download_link, "Download link not found in email"
    logger.info(f"✓ Extracted download link: {download_link}")

    # Step 6: Navigate to download link and download file
    with page.expect_download(timeout=15000) as download_info:
        page.goto(download_link)

    download = download_info.value
    logger.info(f"✓ Downloaded file: {download.suggested_filename}")

    # Step 7: Verify download contents
    with tempfile.TemporaryDirectory() as temp_dir:
        download_path = os.path.join(temp_dir, download.suggested_filename)
        download.save_as(download_path)

        # Verify file size
        file_size = os.path.getsize(download_path)
        assert file_size > 0, "Downloaded file is empty"
        logger.info(f"✓ File size: {file_size} bytes")

        # Optional: Verify contents based on format
        if download_path.endswith('.zip'):
            verify_zip_contents(download_path, test_email)
        elif download_path.endswith('.json'):
            verify_json_contents(download_path, test_email)

    logger.info("✓ Full email-integrated download test PASSED")
```

#### Step 5: Add Content Verification

```python
def verify_zip_contents(zip_path: str, test_email: str):
    """Verify ZIP contains expected data files."""
    import zipfile

    with zipfile.ZipFile(zip_path, 'r') as zip_file:
        files = zip_file.namelist()
        logger.info(f"ZIP contains {len(files)} files: {files}")

        # Verify expected files are present
        expected_patterns = ['data.json', 'user_data', test_email]
        for pattern in expected_patterns:
            matches = [f for f in files if pattern in f]
            if matches:
                logger.info(f"✓ Found file matching '{pattern}': {matches}")

def verify_json_contents(json_path: str, test_email: str):
    """Verify JSON contains user's data."""
    import json

    with open(json_path, 'r') as f:
        data = json.load(f)

    # Verify email is present in data
    data_str = json.dumps(data).lower()
    assert test_email.lower() in data_str, f"Email {test_email} not found in data package"
    logger.info(f"✓ Verified email {test_email} present in data package")

    # Log data structure
    logger.info(f"Data package structure: {list(data.keys())}")
```

### Advantages

✅ Tests complete real-world workflow
✅ Verifies email delivery
✅ Validates email link format
✅ Tests authentication/tokens in URLs
✅ Can verify actual data contents
✅ Catches email-specific bugs

### Challenges

⚠️ External dependency (email service)
⚠️ Network latency/delays
⚠️ Email service rate limits
⚠️ More complex test setup
⚠️ Potential flakiness
⚠️ API keys required

### Environment Setup

```bash
# Required environment variables
export MAILINATOR_API_KEY=your_api_key_here
export FIDES_USERNAME=root_user
export FIDES_PASSWORD=Testpassword1!

# Install additional dependencies
pip install beautifulsoup4
```

### Configuration

Add to `pytest.ini`:

```ini
[pytest]
markers =
    email_integration: Tests that require email service integration
```

Add to `requirements.txt`:

```
beautifulsoup4>=4.12.0
```

---

## Comparison: Option A vs Option B

| Feature | Option A (Current) | Option B (Future) |
|---------|-------------------|-------------------|
| **Email Testing** | ❌ Not tested | ✅ Full email workflow |
| **Setup Complexity** | ✅ Simple | ⚠️ Complex |
| **Execution Speed** | ✅ Fast (~30s) | ⚠️ Slower (~2-3 min) |
| **External Dependencies** | ✅ None | ⚠️ Email service required |
| **CI/CD Ready** | ✅ Yes | ⚠️ Requires API keys |
| **Flakiness** | ✅ Low | ⚠️ Medium-High |
| **Data Verification** | ⚠️ Basic | ✅ Comprehensive |
| **Real-world Coverage** | ⚠️ Partial | ✅ Complete |

---

## Recommended Strategy

### Phase 1: Current (Option A) ✅
Use simulated download verification for:
- Regular regression testing
- CI/CD pipeline
- Quick feedback loops
- Dashboard UI testing

### Phase 2: Future (Option B) 📋
Implement email integration for:
- Weekly/nightly comprehensive tests
- Pre-release validation
- Email delivery verification
- Full end-to-end confidence

### Hybrid Approach
Run both tests:
- **Option A**: Every commit/PR (fast feedback)
- **Option B**: Scheduled runs (comprehensive validation)

---

## Troubleshooting

### Common Issues

#### Issue: Download link not found in UI
**Solution**:
- Check if download requires additional navigation
- Verify CSR approval completed successfully
- Increase wait time for data package generation
- Check dashboard permissions/role

#### Issue: Download timeout
**Solution**:
- Increase timeout in `expect_download()`
- Verify network connectivity
- Check file size (large files take longer)
- Test on faster environment

#### Issue: Invalid file format
**Solution**:
- Check Fides configuration for export format
- Verify backend data package generation
- Review server logs for errors

#### Issue: Email not received (Option B)
**Solution**:
- Verify email service API key
- Check email service rate limits
- Increase polling timeout
- Verify SMTP configuration in Fides

---

## Future Enhancements

1. **Content Validation**
   - Parse ZIP/JSON contents
   - Verify all user data fields present
   - Check data format/schema

2. **Multiple Format Testing**
   - Test different export formats (ZIP, JSON, CSV)
   - Verify format selection in Privacy Center

3. **Large Data Testing**
   - Test with users having extensive data
   - Verify download performance
   - Test partial/chunked downloads

4. **Expiration Testing**
   - Test download link expiration
   - Verify time-limited access
   - Test token invalidation

5. **Error Scenarios**
   - Test download with expired link
   - Test download with invalid token
   - Test concurrent downloads
   - Test download interruption/resume

---

## Related Documentation

- [README_TESTING.md](README_TESTING.md) - Main testing guide
- [AI_DEVELOPMENT_DIARY.md](AI_DEVELOPMENT_DIARY.md) - Development history
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues and solutions
- [TEST_COVERAGE_ANALYSIS.md](TEST_COVERAGE_ANALYSIS.md) - Coverage metrics

---

*Test Status: Option A - Implemented | Option B - Planned*
