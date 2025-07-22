# Contributing to Character Live MVP

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## 🚀 Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/character-live-mvp.git`
3. Set up the development environment: `make setup`
4. Create a new branch: `git checkout -b feature/your-feature-name`

## 📋 Development Process

### Branch Naming Convention

- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation changes
- `refactor/` - Code refactoring
- `test/` - Test additions or fixes
- `chore/` - Maintenance tasks

### Commit Messages

Follow the conventional commits specification:

```
type(scope): subject

body

footer
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Maintenance tasks

Example:
```
feat(api): add Linear webhook support

- Implement webhook endpoint for Linear events
- Add event processing logic
- Update documentation

Closes #123
```

### Code Style

- Python code follows PEP 8
- Use `black` for formatting: `make format`
- Use `ruff` for linting: `make lint`
- Type hints are required for all functions

### Testing

- Write tests for all new features
- Maintain test coverage above 80%
- Run tests before submitting: `make test`

## 🔄 Pull Request Process

1. Update documentation if needed
2. Add tests for new functionality
3. Ensure all tests pass
4. Update the README.md if needed
5. Submit a pull request with a clear description

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] New tests added
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
```

## 🐛 Reporting Issues

### Bug Reports

Include:
- Python version
- Operating system
- Steps to reproduce
- Expected behavior
- Actual behavior
- Error messages/logs

### Feature Requests

Include:
- Use case description
- Proposed solution
- Alternative solutions considered
- Additional context

## 📝 Documentation

- Update docstrings for all functions/classes
- Update README for significant changes
- Add inline comments for complex logic
- Update API documentation

## 🔒 Security

- Never commit secrets or credentials
- Report security issues privately
- Follow secure coding practices
- Use environment variables for sensitive data

## 📜 Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive criticism
- Help others learn and grow

## 🤝 Getting Help

- Check existing issues/PRs
- Read the documentation
- Ask in discussions
- Contact maintainers

Thank you for contributing!