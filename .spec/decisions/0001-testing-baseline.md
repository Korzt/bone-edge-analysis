# Testing Baseline

Status: Superseded by [0002-quality-gates](0002-quality-gates.md).

Decision:

Use pytest as the initial test framework.

Reason:

- Widely adopted Python testing framework
- Good GitHub Actions integration
- Supports future unit and integration testing

Initial scope:

- CI verifies test execution only
- No coverage threshold yet
- No linting yet