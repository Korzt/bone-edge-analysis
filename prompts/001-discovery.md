Repository Discovery and Specification Task

You are working on the Bone Edge Analysis repository.

Your task is to analyse the existing repository and populate the `.spec` directory with an accurate understanding of the current state and future direction.

Do not modify application code.
Do not refactor.
Do not create new features.
Do not redesign the implementation yet.

The purpose of this task is discovery, documentation, and establishing architectural guidance.

---

# Repository Context

Bone Edge Analysis is a computer vision project exploring analysis of bone X-ray images.

The project investigates:

- Edge detection
- Contour detection
- Shape analysis
- Circle detection
- Segmentation
- Geometric measurements between bone structures

The repository is transitioning from experimental scripts into a maintainable, user-friendly application.

---

# Code Organisation Model

The repository contains historical experimental implementations.

## Historic Code

Location:


/historic-code


Purpose:

- Preserve previous research experiments
- Provide reference implementations
- Capture algorithm exploration history

Rules:

- Do not modify files in `/historic-code`
- Do not import directly from `/historic-code`
- Treat this as a knowledge source only

---

## Future Application Code

Location:


/src


Purpose:

- New maintainable implementation
- Reusable computer vision components
- Stable APIs
- User-facing workflows

The existing historic implementations should inform the design but should not dictate the future architecture.

---

## Tests

Location:


/tests


Purpose:

- Validate application behaviour
- Protect future refactoring
- Verify computer vision algorithms

---

# Objectives

Complete the following files.

## Discovery

Populate:


.spec/discovery/


Files:

- repository.md
- current-architecture.md
- experiments.md
- historic-code-inventory.md
- technical-debt.md

---

## Steering

Populate:


.spec/steering/


Files:

- product.md
- architecture.md
- coding.md
- testing.md

---

# Discovery Requirements

## repository.md

Document:

- Current repository structure
- Purpose of major directories
- Current entry points
- How the project is currently executed
- Existing dependencies
- Current testing approach
- Current CI status

Clearly separate:

- Current state
- Desired future state

---

## current-architecture.md

Describe the current architecture.

Analyse:

- Current code organisation
- Script relationships
- Data flow
- Shared functionality
- Dependencies between experiments
- Limitations of current structure

Identify where current design prevents:

- Reuse
- Testing
- User-friendly operation
- Future extension

---

## historic-code-inventory.md

Analyse all files under:


/historic-code


For each file document:

- Filename
- Purpose
- Algorithm or technique used
- Inputs
- Outputs
- Dependencies
- Whether functionality appears reusable
- Possible future destination in the new architecture

Example categories:

- Edge detection
- Contour analysis
- Segmentation
- Geometry measurement
- Visualisation
- Experiment/demo code

Do not rewrite the code.

Only document and classify it.

---

## experiments.md

Summarise the research experiments.

For each experiment:

Document:

- Research goal
- Computer vision technique
- Current implementation approach
- Strengths
- Limitations
- Potential future role

---

## technical-debt.md

Identify current issues.

Consider:

### Code structure

- Script-based architecture
- Duplicate logic
- Tight coupling
- Lack of reusable components

### User experience

- Command-line-only execution
- No unified workflow
- Difficult discovery of available functionality

### Engineering

- Missing package structure
- Missing interfaces
- Missing configuration approach
- Missing documentation

### Testing

- Missing automated validation
- Lack of image regression testing
- Lack of algorithm benchmarks

---

# Steering Requirements

Create initial project guidance.

---

## product.md

Describe:

## Purpose

What problem does this project solve?

## Intended users

Consider:

- Researchers
- Engineers
- Medical imaging analysts
- Future non-technical users

## Future workflow

Consider a future experience:


User selects X-ray image
↓
User selects analysis type
↓
System executes pipeline
↓
Results displayed
↓
Measurements exported


Do not design the UI yet.

Only capture product goals.

## Non-goals

Clearly define what this project is not intended to do.

Example:

- Medical diagnosis
- Clinical decision making

---

## architecture.md

Define future architectural principles.

Include:

### Code separation

Historic research code:


/historic-code


Application code:


/src


Tests:


/tests


### Principles

Include guidance such as:

- Algorithms should be independent of user interfaces
- Image processing functions should be independently testable
- File loading should be separated from processing logic
- Experiments should not become production dependencies
- New features should be built around reusable components

Do not prescribe specific frameworks unless already required.

---

## coding.md

Define:

- Python coding standards
- Naming conventions
- Type hint expectations
- Documentation expectations
- Error handling expectations
- Dependency management principles

---

## testing.md

Define:

A testing strategy suitable for computer vision.

Include:

- Unit testing
- Integration testing
- Image-based regression testing
- Expected behaviour validation
- Algorithm comparison testing

---

# Future Product Direction

The project should evolve from:

Current:


python script_name.py


towards a user-friendly workflow.

Possible future directions:

- Command-line application
- Desktop application
- Web interface
- Batch processing pipeline

Do not choose an implementation yet.

Document the requirements and considerations.

---

# Output Rules

Follow these rules:

- Be factual
- Inspect repository contents before making conclusions
- Do not invent functionality
- Mark unknown information as TODO
- Separate observations from recommendations
- Prefer simple architecture
- Avoid unnecessary complexity

The output should provide a reliable foundation for future initiatives and implementation work.