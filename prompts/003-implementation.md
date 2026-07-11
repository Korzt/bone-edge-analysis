# Implementation Task

You are working on the Bone Edge Analysis repository.

Your task is to implement the application code based on the completed architecture in `.spec/architecture/`.

---

# Inputs

Read all of these before writing any code:

- `.spec/architecture/module-map.md`
- `.spec/architecture/interfaces.md`
- `.spec/architecture/data-flow.md`
- `.spec/architecture/dependencies.md`
- `.spec/architecture/implementation-order.md`
- `.spec/architecture/docker.md`
- `.spec/steering/coding.md`
- `.spec/steering/testing.md`

---

# Rules

- Follow the implementation order defined in `.spec/architecture/implementation-order.md` exactly
- Implement ALL steps in sequence — do not skip any
- Each module must match the interfaces defined in `.spec/architecture/interfaces.md`
- Each module must have corresponding tests in `/tests`
- All tests must pass before moving to the next step
- Follow coding standards from `.spec/steering/coding.md`
- Follow testing strategy from `.spec/steering/testing.md`
- Do not import from `/historic-code` — use it as reference only
- Do not modify anything in `/historic-code`

---

# Implementation Process

For each step in the implementation order:

## 1. Create Module Structure

- Create the directory and files as defined in module-map.md
- Add `__init__.py` with public API exports
- Create the implementation files

## 2. Implement Functions

- Match the exact function signatures from interfaces.md
- Include full type hints
- Include Google-style docstrings
- Include input validation (raise ValueError/TypeError as specified)
- Reference historic-code for algorithm logic but rewrite cleanly

## 3. Write Tests

- Create corresponding test file in `/tests`
- Test happy path (correct inputs → correct outputs)
- Test edge cases (empty images, uniform images, boundary values)
- Test error cases (wrong dtype, wrong shape, invalid parameters)
- Use synthetic images (numpy-generated), not fixture files
- Tests must run without GUI (no imshow, no plt.show)

## 4. Verify

- Run `pytest tests/ -v` after each module
- All tests must pass
- Fix any failures before proceeding to the next step

## 5. Proceed to Next Step

- Move to the next module in the implementation order
- Repeat until all steps are complete

---

# Package Setup

Before implementing the first module, create the project package structure:

- `pyproject.toml` with project metadata and dependencies (pinned versions)
- `src/__init__.py`
- `src/core/__init__.py`
- `src/service/__init__.py`
- `src/web/__init__.py`
- `tests/__init__.py`
- `tests/conftest.py` with shared fixtures (e.g., synthetic image generators)

---

# Web Layer Implementation

When implementing the Flask web layer:

- Use Flask app factory pattern
- Create Jinja2 templates for the UI
- Implement AJAX endpoints returning JSON (base64 image + measurements)
- Implement the algorithm listing endpoint (serves registry data to frontend)
- Frontend JavaScript should:
  - Fetch algorithm list and render parameter controls dynamically
  - Submit analysis requests via fetch() (no page reload)
  - Display result image and measurements inline
  - Show error messages from the API
- Keep CSS minimal and functional (no framework required, but use one if it speeds things up)

---

# Docker Implementation

After the web layer is complete:

- Create `Dockerfile` as specified in `.spec/architecture/docker.md`
- Create `docker-compose.yml` for local development
- Create `.dockerignore`
- Verify the application builds and runs:
  - `docker compose build`
  - `docker compose up`
  - Application accessible at http://localhost:5000
  - Upload an image and run an algorithm successfully

---

# Final Verification

After all steps are complete:

1. Run full test suite: `pytest tests/ -v`
2. Build Docker image: `docker compose build`
3. Start application: `docker compose up`
4. Verify manually (describe what to test):
   - Homepage loads
   - Algorithm list populates
   - Image upload works
   - Algorithm execution returns results
   - Error handling works (upload invalid file, use bad parameters)
5. All tests pass, application runs, Docker builds cleanly

---

# Output Summary

When complete, provide a summary of:

- Modules implemented (list)
- Total tests written and passing
- Docker build status
- Any deviations from the architecture (with justification)
- Any assumptions made
