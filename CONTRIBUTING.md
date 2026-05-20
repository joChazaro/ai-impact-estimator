# Contributing to AI Impact Estimator

Thank you for your interest in contributing! This document provides guidelines for developing and contributing to the AI Impact Estimator project.

## 🚀 Development Setup

### Prerequisites

- **Python 3.11+** - Core implementation language
- **Git** - Version control
- **Virtual environment tool** - venv or conda

### Initial Setup

```bash
# 1. Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/ai-impact-estimator.git
cd ai-impact-estimator

# 2. Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install development tools
pip install -e ".[dev]"  # When setup.py exists

# 5. Run tests to verify setup
pytest tests/ -v
```

### Project Structure

```
ai-impact-estimator/
├── src/
│   ├── core/
│   │   ├── models/          # Pydantic data models
│   │   ├── calculation/     # Impact calculation engine
│   │   ├── tracking/        # Session management and capture
│   │   ├── reporting/       # Report generation and formatting
│   │   └── phase/           # Phase detection system
│   ├── data/                # Model profiles and static data
│   └── extensions/          # IDE extensions (planned)
├── tests/
│   ├── contract/            # JSON schema validation tests
│   ├── integration/         # End-to-end workflow tests
│   └── unit/                # Component-level tests
└── specs/                   # Feature specifications and design docs
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test suite
pytest tests/unit/ -v
pytest tests/integration/ -v
pytest tests/contract/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html --cov-report=term

# Run specific test file
pytest tests/unit/test_phase_detection.py -v

# Run specific test
pytest tests/unit/test_reporting.py::TestContextualComparisons::test_cost_comparison_to_coffee -v
```

### Test Requirements

- **Minimum coverage**: 80% (currently at 85.6%)
- **All tests must pass** before submitting PR
- **TDD approach**: Write tests before implementation
- **Test naming**: Use descriptive names that explain what is being tested

### Writing Tests

```python
"""
Test module docstring explaining what is being tested.
"""

import pytest

class TestFeature:
    """Test feature description."""

    def test_specific_behavior(self) -> None:
        """Test that specific behavior works correctly."""
        # Arrange
        setup_data = create_test_data()
        
        # Act
        result = perform_action(setup_data)
        
        # Assert
        assert result == expected_value
        assert result.property == expected_property
```

## 📝 Code Style

### Python Code Guidelines

Follow PEP 8 and the project's existing patterns:

```python
# Type hints for all public functions
def calculate_impact(
    tokens: int,
    model: str,
    vendor: str
) -> ImpactCalculation:
    """
    Calculate impact metrics for AI interaction.
    
    Args:
        tokens: Total token count
        model: Model identifier
        vendor: Vendor name
        
    Returns:
        Calculated impact metrics
        
    Raises:
        ValueError: If model not found in profiles
    """
    pass

# Use Pydantic for data models
class MyModel(BaseModel):
    """Model description."""
    
    field_name: str = Field(description="Field description")
    optional_field: int | None = Field(default=None, description="Optional field")
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {"example": {...}}
```

### Code Quality Tools (Planned)

```bash
# Type checking
mypy src/

# Linting
ruff check src/

# Formatting
black src/

# Import sorting
isort src/
```

## 🏗️ Architecture Principles

### Constitution Compliance

The project follows a "constitution" of development principles:

1. **Testing Excellence**
   - 80% minimum test coverage
   - TDD approach (test-first development)
   - Comprehensive test suites (contract, integration, unit)

2. **Code Quality**
   - Type hints for all public APIs
   - Descriptive names, minimal comments
   - Error messages follow "[What] → [Why] → [How to fix]" pattern

3. **User Experience Consistency**
   - Zero-friction workflow (no manual logging)
   - <10ms capture latency
   - <1s UI update time
   - Clear, actionable reports

### Data Models

- Use **Pydantic 2.x** for all data models
- Include docstrings and Field descriptions
- Provide example data in Config.json_schema_extra
- Use type hints consistently

### Error Handling

```python
# Descriptive error messages with guidance
raise ValueError(
    f"Model '{model}' not found in profiles\n"
    "→ Why: This model may not be supported yet\n"
    "→ How to fix: Check src/data/model-profiles.json for supported models"
)
```

## 🔄 Git Workflow

### Branch Naming

- `feature/descriptive-name` - New features
- `fix/issue-description` - Bug fixes
- `docs/what-changed` - Documentation updates
- `test/what-tested` - Test additions/improvements
- `refactor/what-changed` - Code refactoring

### Commit Messages

Use conventional commits format:

```
type(scope): brief description

Detailed explanation if needed

Relates to #issue-number
```

**Types**: feat, fix, docs, test, refactor, perf, chore

**Examples**:
```
feat(phase-detection): add commit message parser

Implements parsing of conventional commit messages to detect
development phases based on commit prefixes like feat:, fix:, refactor:

Relates to #42

test: add phase detection unit tests

refactor(reporting): extract comparison functions to separate module
```

### Pull Request Process

1. **Create feature branch** from `main`
2. **Implement changes** following TDD approach
3. **Run tests** and ensure all pass with 80%+ coverage
4. **Update documentation** if adding new features
5. **Submit PR** with clear description of changes
6. **Respond to feedback** from code review
7. **Squash and merge** once approved

## 📚 Documentation

### Code Documentation

- **Docstrings**: All public functions, classes, and modules
- **Type hints**: All function parameters and return types
- **Examples**: Include usage examples in docstrings for complex APIs
- **Inline comments**: Only when code intent is not obvious

### Project Documentation

- **specs/**: Feature specifications and design documents
- **README.md**: Project overview and quick start
- **CONTRIBUTING.md**: This file - development guidelines
- **quickstart.md**: Detailed getting started guide

## 🐛 Reporting Issues

### Bug Reports

Include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Relevant logs or error messages

### Feature Requests

Include:
- Use case description
- Expected behavior
- Why this would be valuable
- Possible implementation approach (optional)

## 🤝 Code Review Guidelines

### As a Reviewer

- Be constructive and respectful
- Focus on code quality, not personal preferences
- Suggest improvements, don't just criticize
- Approve when standards are met

### As an Author

- Respond to all comments
- Ask questions if feedback is unclear
- Make requested changes or explain why not
- Be open to suggestions and learning

## 📊 Performance Guidelines

Target metrics:
- **Capture latency**: <10ms per interaction
- **Memory footprint**: <50MB during 8-hour session
- **CPU usage**: <1% average during idle
- **Report generation**: <1s for typical session

## 🔒 Security & Privacy

- **No telemetry**: All processing is local
- **No cloud dependencies**: No external API calls for tracking
- **Local storage only**: Data stored in .ai-impact/ directory
- **User control**: Users can delete data anytime

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## ❓ Questions?

- Open an issue for technical questions
- Start a discussion for broader topics
- Tag maintainers for urgent matters

---

**Thank you for contributing to transparent and sustainable AI-assisted development!** 🌱
