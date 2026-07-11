# Feature Prompt Template

Replace `{FEATURE_NAME}` and `{FEATURE_SLUG}` throughout, then fill in the Feature Description section. Run this prompt to execute all 4 stages.

---

# Feature Description

> **Name**: {FEATURE_NAME}
> **Slug**: {FEATURE_SLUG}
> **Category**: (edge_detection | contours | shapes | segmentation | measurement | other)
> **Summary**: One sentence describing what this feature does.
> **Motivation**: Why add this? What problem does it solve or what does it improve?

---

# Stage 1: Discovery

Read the following before making decisions:

- `src/core/` — existing modules and algorithms
- `src/core/algorithms.py` — current registrations
- `src/core/types.py` — shared data types
- `.spec/architecture/interfaces.md` — interface contracts

Produce `.spec/features/{FEATURE_SLUG}/discovery.md` containing:

- What existing code is relevant (modules, functions, patterns to follow)
- What will be affected (new file? modification to existing?)
- Any new dependencies required
- Any edge cases or constraints specific to this feature
- Which historic-code files inform this implementation (if any)

Keep it brief — a few paragraphs, not a full inventory.

---

# Stage 2: Architecture

Produce `.spec/features/{FEATURE_SLUG}/architecture.md` containing:

- File location (which module, which file)
- Function signature with full type hints
- Parameter schema for registry (name, type, default, min, max, description)
- Return value specifics (what's in measurements, what's in metadata)
- How it integrates with existing code (imports, patterns)
- Any shared code it reuses from preprocessing or other modules

This should be directly implementable — no ambiguity.

---

# Stage 3: Implementation

Using the architecture from Stage 2:

1. Implement the algorithm function
2. Register it in `src/core/algorithms.py`
3. Write tests in `tests/` covering:
   - Happy path (correct output on known input)
   - Edge cases (uniform image, boundary parameter values)
   - Error cases (wrong dtype, invalid parameters)
4. Run `PYTHONPATH=. pytest tests/ -v` — all tests must pass

---

# Stage 4: Review

Produce `.spec/features/{FEATURE_SLUG}/review.md` containing:

- Does the implementation match the architecture spec? (PASS/FAIL per check)
- Are tests comprehensive? (list what's tested)
- Any issues found? (severity + fix)
- Integration check: does the algorithm appear in `/api/algorithms` and work end-to-end?

---

# Rules

- Follow coding standards from `.spec/steering/coding.md`
- Follow testing strategy from `.spec/steering/testing.md`
- Do not modify existing algorithms
- Do not modify Flask routes (registry handles discovery)
- Keep the implementation self-contained in the appropriate core module
