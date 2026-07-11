# Review Task

You are working on the Bone Edge Analysis repository.

Your task is to review the implemented application code against the architecture specification and verify correctness.

---

# Inputs

Read all of these:

- `.spec/architecture/module-map.md`
- `.spec/architecture/interfaces.md`
- `.spec/architecture/data-flow.md`
- `.spec/architecture/dependencies.md`
- `.spec/architecture/docker.md`
- `.spec/steering/coding.md`
- `.spec/steering/testing.md`

Then review the implementation in `/src` and `/tests`.

---

# Review Checklist

## Architecture Compliance

For each module defined in module-map.md:

- [ ] Module exists at the correct path
- [ ] Public API matches interfaces.md (function names, signatures, return types)
- [ ] Dependencies follow the rules in dependencies.md (no forbidden imports)
- [ ] Core modules do not import Flask or web libraries
- [ ] Service modules do not import Flask
- [ ] Web modules do not import directly from core (only via service)
- [ ] No imports from `/historic-code`

## Interface Contracts

For each function defined in interfaces.md:

- [ ] Signature matches exactly (parameter names, types, defaults)
- [ ] Docstring present and describes behaviour
- [ ] Input validation implemented (raises correct exceptions)
- [ ] Output matches guaranteed type and format
- [ ] Edge cases handled (empty input, boundary values)

## Coding Standards

Check against `.spec/steering/coding.md`:

- [ ] PEP 8 compliance
- [ ] Type hints on all public functions
- [ ] Google-style docstrings
- [ ] snake_case for functions/variables, PascalCase for classes
- [ ] No bare except clauses
- [ ] No hardcoded file paths
- [ ] No GUI calls (cv2.imshow, plt.show, cv2.waitKey)

## Testing

Check against `.spec/steering/testing.md`:

- [ ] Every public function has corresponding tests
- [ ] Tests cover happy path, edge cases, and error cases
- [ ] Tests use synthetic images (not file fixtures)
- [ ] Tests run without GUI
- [ ] All tests pass (`pytest tests/ -v`)
- [ ] Tests are deterministic (no random failures)

## Algorithm Registry

- [ ] All algorithms are registered with correct metadata
- [ ] Parameter schemas are complete (type, default, min, max, description)
- [ ] Adding a new algorithm requires no route changes
- [ ] Algorithm list endpoint returns correct schema

## Web Layer

- [ ] Flask app factory pattern used
- [ ] Routes are thin (validation + delegation only)
- [ ] AJAX endpoints return proper JSON responses
- [ ] Error responses use correct HTTP status codes (400, 413, 422, 500)
- [ ] Frontend dynamically renders algorithm controls from schema
- [ ] Image upload works (multipart form)
- [ ] Results display without page reload

## Docker

- [ ] Dockerfile builds successfully
- [ ] Uses opencv-python-headless
- [ ] Uses gunicorn (not Flask dev server)
- [ ] Non-root user configured
- [ ] .dockerignore excludes historic-code, .git, __pycache__
- [ ] docker-compose.yml works for local development
- [ ] Health check endpoint responds
- [ ] Application accessible at configured port

## Security

- [ ] No secrets hardcoded in source
- [ ] Upload size limit enforced
- [ ] Image dimensions validated before processing
- [ ] File type validated (not just extension — check magic bytes or content)
- [ ] No path traversal vulnerabilities in file handling
- [ ] Error responses do not leak stack traces to client

---

# Review Output

Produce a review report at:

```
.spec/review/
```

Files:

### compliance.md

For each checklist item:

- Status: PASS / FAIL / PARTIAL
- Notes: What was found (for failures, describe the issue and fix needed)

### issues.md

List all issues found, ordered by severity:

- **Critical**: Breaks functionality, security vulnerability, or architecture violation
- **Major**: Missing feature, incorrect behaviour, or significant deviation from spec
- **Minor**: Style issue, missing docstring, suboptimal implementation

For each issue:

- File and line number
- Description
- Severity
- Suggested fix

### improvements.md

Suggestions for future improvement (not blocking):

- Performance optimisations
- Additional algorithms to add
- UX improvements
- Test coverage gaps
- Documentation improvements

---

# Rules

- Do not modify any code during review
- Be specific — reference file paths and line numbers
- Distinguish between "incorrect" and "could be better"
- If the architecture was deviated from with justification, note it but do not mark as failure
- Run the test suite and report results
- Attempt to build and run Docker and report results
