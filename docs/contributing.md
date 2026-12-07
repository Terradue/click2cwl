# Contribute and build documentation

Run these commands from a repository checkout with Python and Hatch available.
For an editable installation in your active environment:

```console
python -m pip install -e .
```

## Run quality checks

Use the non-mutating checks configured in `pyproject.toml`:

```console
hatch run dev:format-check
hatch run dev:lint-check
hatch run dev:typecheck
hatch run dev:security
hatch run test:test
```

The test environment defines a Python 3.11–3.15 matrix. Hatch needs the matching
interpreters to run the full matrix. `hatch run dev:check` combines static checks
and tests in the development environment; it does not replace the test matrix.

Follow the repository's `AGENTS.md` for annotations, documentation, design, and
schema-first rules when changing code.

## Build distributions

```console
hatch build
```

The resulting distributions are written to `dist/`.

## Preview and build the documentation

Install the packages used by the MkDocs configuration:

```console
python -m pip install mkdocs mkdocs-material mkdocs-jupyter
mkdocs serve
```

Before submitting documentation changes, check the site build:

```console
mkdocs build --strict
```

Keep tutorials focused on a guided learning outcome, how-to guides on a specific
task, reference on precise lookup information, and explanation on design and
trade-offs. Update `mkdocs.yml` when adding a page and link related material
instead of duplicating it.
