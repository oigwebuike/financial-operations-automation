# Contributing to Financial Operations Automation

We love your input! We want to make contributing to this project as easy and transparent as possible, whether it's:

- Reporting a bug
- Discussing the current state of the code
- Submitting a fix
- Proposing new features
- Becoming a maintainer

## 🚀 **Quick Start for Contributors**

1. **Fork the repository**
2. **Clone your fork**: `git clone https://github.com/yourusername/financial-operations-automation.git`
3. **Install development dependencies**: `pip install -r requirements/streamlit_requirements.txt -r requirements/flask_requirements.txt`
4. **Install dev tools**: `pip install pytest black flake8 pre-commit`
5. **Create a branch**: `git checkout -b feature/amazing-feature`
6. **Make your changes**
7. **Run tests**: `pytest tests/ -v`
8. **Submit a pull request**

## 📋 **Development Workflow**

### **Setting Up Development Environment**

```bash
# Clone the repository
git clone https://github.com/yourusername/financial-operations-automation.git
cd financial-operations-automation

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install all dependencies
pip install -r requirements/streamlit_requirements.txt
pip install -r requirements/flask_requirements.txt

# Install development tools
pip install pytest pytest-cov black flake8 pre-commit

# Set up pre-commit hooks (optional but recommended)
pre-commit install
```

### **Code Style Guidelines**

We use **Black** for code formatting and **flake8** for lining:

```bash
# Format code
black --line-length=100 .

# Check linting
flake8 --max-line-length=100 --ignore=E203,W503 .

# Run both as part of development
python -m black . && python -m flake8 --max-line-length=100 .
```

**Key Style Points**:
- **Line length**: 100 characters maximum
- **Imports**: Organized (standard library, third-party, local)
- **Type hints**: Use them for function parameters and returns
- **Docstrings**: Use Google-style docstrings for functions and classes
- **Variable names**: Descriptive and clear

### **Testing Requirements**

All contributions must include appropriate tests:

```bash
# Run the full test suite
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Test specific files
pytest tests/test_integrations.py -v
```

**Testing Guidelines**:
- **Unit tests**: For individual functions and methods
- **Integration tests**: For API interactions and workflows
- **Mock external APIs**: Use demo mode or mocks for external services
- **Test edge cases**: Error handling, empty data, invalid inputs
- **Maintain >80% coverage**: Check coverage report

## 🐛 **Bug Reports**

Great bug reports tend to have:

- **Clear title**: Summarize the issue in the title
- **Environment details**: OS, Python version, package versions
- **Steps to reproduce**: Minimal reproducible example
- **Expected vs actual behavior**: What should happen vs what happens
- **Error messages**: Full stack traces when applicable
- **Screenshots**: If UI-related

**Bug Report Template**:
```markdown
## Bug Description
Brief description of the issue

## Environment
- OS: [e.g., Ubuntu 20.04, Windows 10, macOS 12]
- Python: [e.g., 3.9.7]
- Package versions: [run `pip list` and paste relevant packages]

## Steps to Reproduce
1. Step one
2. Step two
3. Step three

## Expected Behavior
What you expected to happen

## Actual Behavior
What actually happened

## Error Messages
```
paste full error message here
```

## Additional Context
Any other context about the problem
```

## 💡 **Feature Requests**

We welcome feature requests! Please:

1. **Check existing issues** to avoid duplicates
2. **Describe the problem** you're trying to solve
3. **Propose a solution** with details about implementation
4. **Consider backwards compatibility**
5. **Think about testing** how the feature would be tested

**Feature Request Template**:
```markdown
## Feature Description
Brief description of the feature

## Problem Statement
What problem does this solve?

## Proposed Solution
Detailed description of your proposed solution

## Alternative Solutions
Other approaches you've considered

## Implementation Details
Technical details about implementation

## Testing Strategy
How should this feature be tested?
```

## 🔧 **Pull Request Process**

### **Before Submitting**

1. **Create an issue** first (unless it's a trivial fix)
2. **Fork the repository** and create a feature branch
3. **Make your changes** following the style guidelines
4. **Add tests** for your changes
5. **Update documentation** if needed
6. **Test thoroughly** in both demo and real API modes

### **Pull Request Guidelines**

**Good PR Title Examples**:
- `feat: Add customer lifetime value analysis`
- `fix: Handle empty CSV files in data analyzer`
- `docs: Update installation instructions for Windows`
- `test: Add integration tests for Stripe webhook handling`

**PR Description Should Include**:
- **Summary**: What changes are being made
- **Motivation**: Why are these changes needed
- **Testing**: How were the changes tested
- **Breaking changes**: Any breaking changes
- **Screenshots**: For UI changes

**PR Checklist**:
- [ ] Code follows style guidelines (Black, flake8)
- [ ] Self-review completed
- [ ] Tests added for new functionality
- [ ] All tests pass (`pytest tests/ -v`)
- [ ] Documentation updated if needed
- [ ] No breaking changes (or clearly documented)

### **Review Process**

1. **Automated checks**: GitHub Actions will run tests
2. **Code review**: Maintainers will review your code
3. **Feedback**: Address any requested changes
4. **Approval**: Once approved, your PR will be merged

## 📁 **Project Structure**

Understanding the project structure helps with contributions:

```
financial-operations-automation/
├── streamlit_dashboard/          # Streamlit application
│   ├── app.py                   # Main Streamlit app
│   └── components/              # Reusable components
├── flask_dashboard/             # Flask application
│   ├── app.py                   # Main Flask app
│   └── config.py                # Configuration management
├── make_automation/             # Make.com documentation
├── tests/                       # Test suite
├── requirements/                # Dependencies
└── docs/                        # Documentation
```

**Where to Add Changes**:
- **New Streamlit features**: `streamlit_dashboard/components/`
- **New Flask routes**: `flask_dashboard/app.py`
- **Configuration options**: `flask_dashboard/config.py` and `.env.example`
- **Documentation**: `docs/` directory
- **Tests**: `tests/` directory

## 🧪 **Testing Guidelines**

### **Test Categories**

1. **Unit Tests**: Test individual functions
   ```python
   def test_calculate_churn_risk():
       """Test churn risk calculation logic"""
       # Test implementation
   ```

2. **Integration Tests**: Test API interactions
   ```python
   def test_stripe_integration():
       """Test Stripe API integration in demo mode"""
       # Test implementation
   ```

3. **End-to-End Tests**: Test complete workflows
   ```python
   def test_csv_analysis_workflow():
       """Test complete CSV analysis workflow"""
       # Test implementation
   ```

### **Mock External Services**

Always mock external API calls in tests:

```python
@patch('stripe.PaymentIntent.list')
def test_get_payment_intents(self, mock_stripe_list):
    # Mock setup
    mock_stripe_list.return_value.data = [mock_payment]
    
    # Test implementation
    client = StripeIntegration("test_key")
    payments = client.get_payment_intents()
    
    # Assertions
    assert len(payments) == 1
```

## 📚 **Documentation**

### **Code Documentation**

Use Google-style docstrings:

```python
def calculate_churn_risk(customer_data: Dict, usage_data: Dict) -> float:
    """Calculate churn risk score for a customer.
    
    Args:
        customer_data: Customer information including subscription details
        usage_data: Customer usage patterns and engagement metrics
        
    Returns:
        Churn risk score between 0.0 and 1.0
        
    Raises:
        ValueError: If required customer data is missing
        
    Example:
        >>> risk = calculate_churn_risk(customer, usage)
        >>> print(f"Churn risk: {risk:.2%}")
    """
```

### **README Updates**

When adding features, update:
- Feature list in README
- Installation instructions (if needed)
- Usage examples
- Configuration options

## 🚀 **Release Process**

### **Version Numbers**

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backwards compatible)
- **PATCH**: Bug fixes (backwards compatible)

### **Release Checklist**

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version number bumped
- [ ] Changelog updated
- [ ] Release notes prepared

## 🤝 **Community Guidelines**

### **Code of Conduct**

- **Be respectful**: Treat everyone with respect
- **Be collaborative**: Work together constructively
- **Be inclusive**: Welcome newcomers and diverse perspectives
- **Be helpful**: Share knowledge and help others learn

### **Communication**

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Pull Requests**: For code contributions
- **Email**: For security issues or private matters

## 🏷️ **Labels and Tags**

We use labels to categorize issues and PRs:

**Type Labels**:
- `bug`: Something isn't working
- `enhancement`: New feature or request
- `documentation`: Improvements or additions to documentation
- `question`: Further information is requested

**Priority Labels**:
- `high-priority`: Important issues that should be addressed soon
- `low-priority`: Nice to have improvements

**Status Labels**:
- `good-first-issue`: Good for newcomers
- `help-wanted`: Extra attention is needed
- `wontfix`: This will not be worked on

## 🎯 **Areas Needing Contributions**

We especially welcome contributions in:

- **Additional integrations**: Other payment processors or billing systems
- **Advanced analytics**: More sophisticated churn prediction models
- **UI/UX improvements**: Better dashboards and user experience
- **Documentation**: Tutorials, examples, and guides
- **Testing**: More comprehensive test coverage
- **Performance**: Optimization and scalability improvements

## 📞 **Getting Help**

If you need help with contributing:

1. **Check the documentation**: README and docs/ directory
2. **Search existing issues**: Someone might have had the same question
3. **Create a discussion**: Use GitHub Discussions for questions
4. **Join the community**: Connect with other contributors

## 🙏 **Recognition**

Contributors will be:
- Listed in the project's contributors section
- Mentioned in release notes for significant contributions
- Given credit in documentation for major features

Thank you for contributing to Financial Operations Automation! 🎉
