# Contributing to SFT Dataset Generator

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/dataset-augmenter.git`
3. Create a new branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes thoroughly
6. Commit with clear messages: `git commit -m "Add feature: description"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Open a Pull Request

## Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/dataset-augmenter.git
cd dataset-augmenter

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your test API credentials
```

## Code Style

- Follow PEP 8 guidelines for Python code
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and concise
- Comment complex logic

## Adding New Agents

To add a new generation agent:

1. Create a new file in `agents/` directory
2. Define Pydantic models for input/output
3. Implement the agent logic
4. Add configuration to `config.yaml`
5. Update documentation in README

Example agent structure:

```python
from pydantic import BaseModel, Field
from openai import OpenAI
import os

class YourAgentOutput(BaseModel):
    result: str = Field(..., description="Description of output")

def your_agent_function(input_data):
    # Your implementation
    pass
```

## Testing

Before submitting a PR:

1. Test with small datasets first
2. Verify all modes work: `qa`, `multi-turn`, `orpo`
3. Check that output files are generated correctly
4. Ensure no sensitive data is included

## Documentation

- Update README.md for new features
- Add examples for new functionality
- Update CHANGELOG.md with your changes
- Include docstrings in your code

## Commit Messages

Use clear, descriptive commit messages:

- `feat: Add new ORPO generator variant`
- `fix: Correct QA validation logic`
- `docs: Update README with new examples`
- `refactor: Simplify multi-turn conversation logic`
- `test: Add validation tests`

## Pull Request Guidelines

Your PR should:

1. Have a clear title describing the change
2. Include a description of what was changed and why
3. Reference any related issues
4. Include tests if applicable
5. Update documentation as needed

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person
- Help others learn and grow

## Questions?

If you have questions:

- Open an issue for discussion
- Check existing issues and PRs
- Review the documentation

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

Thank you for contributing! 🎉
