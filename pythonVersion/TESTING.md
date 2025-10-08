# GetGSA Python Version - Testing Guide

## Overview

This guide covers testing the Python version of GetGSA.

## Prerequisites

- Python 3.9+
- Virtual environment activated
- Dependencies installed

## Running Tests

### Install Test Dependencies

```bash
pip install pytest pytest-cov pytest-flask
```

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html --cov-report=term
```

### Run Specific Test File

```bash
pytest tests/test_redaction.py
```

### Run with Verbose Output

```bash
pytest -v
```

## Test Structure

```
tests/
├── __init__.py
├── conftest.py           # Pytest fixtures
├── test_redaction.py     # PII redaction tests
├── test_document_parser.py  # Document parsing tests
├── test_vector_store.py  # Vector store tests
├── test_ai_service.py    # AI service tests
├── test_routes.py        # API route tests
└── test_integration.py   # Integration tests
```

## Writing Tests

### Example Test

```python
import pytest
from src.services.redaction import redact_pii

def test_email_redaction():
    """Test that emails are properly redacted"""
    text = "Contact me at john@example.com"
    result = redact_pii(text)
    
    assert "[REDACTED_EMAIL]" in result.redacted_text
    assert "john@example.com" not in result.redacted_text
    assert result.redaction_count == 1
```

### Using Fixtures

```python
@pytest.fixture
def sample_document():
    """Provide sample document for testing"""
    return {
        'filename': 'test.pdf',
        'content': 'Sample content',
        'mime_type': 'application/pdf'
    }

def test_with_fixture(sample_document):
    """Test using fixture"""
    assert sample_document['filename'] == 'test.pdf'
```

## Test Coverage Goals

- Overall: > 80%
- Critical paths: > 95%
- Services: > 90%
- Routes: > 85%

## Manual Testing

### 1. Health Check

```bash
curl http://localhost:3000/api/healthz
```

### 2. Document Ingest

```bash
curl -X POST -F "document=@sample.pdf" http://localhost:3000/api/ingest
```

### 3. Document Analysis

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"request_id":"uuid-here"}' \
  http://localhost:3000/api/analyze
```

## Continuous Integration

For CI/CD pipelines:

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: pytest --cov=src
```

## Common Issues

### Import Errors

Make sure to run tests from the project root:
```bash
cd pythonVersion
pytest
```

### Database Errors

Clean test database between runs:
```bash
rm -rf data/test_*.db
pytest
```

### Ollama Not Running

Mock Ollama for unit tests:
```python
from unittest.mock import patch

@patch('src.services.ai_service.call_ollama')
def test_classification(mock_ollama):
    mock_ollama.return_value = '{"documentType": "company_profile", "confidence": 0.9}'
    # ... test code
```

## Performance Testing

### Load Testing with Locust

```bash
pip install locust
locust -f tests/locustfile.py
```

### Example Locustfile

```python
from locust import HttpUser, task, between

class GetGSAUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def health_check(self):
        self.client.get("/api/healthz")
    
    @task(3)
    def ingest_document(self):
        files = {'document': open('sample.pdf', 'rb')}
        self.client.post("/api/ingest", files=files)
```

## Security Testing

### Check for Vulnerabilities

```bash
pip install safety
safety check
```

### SQL Injection Testing

Use SQLAlchemy parameterized queries (already implemented).

### XSS Testing

Test frontend with various input payloads.

## Best Practices

1. **Test isolation**: Each test should be independent
2. **Mock external services**: Don't depend on Ollama for unit tests
3. **Clean up**: Remove test data after tests
4. **Meaningful names**: Use descriptive test function names
5. **Arrange-Act-Assert**: Follow AAA pattern
6. **Edge cases**: Test boundary conditions
7. **Error cases**: Test error handling

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.3.x/testing/)
- [Coverage.py](https://coverage.readthedocs.io/)
