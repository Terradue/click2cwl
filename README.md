# click2cwl

[![PyPI - Version](https://img.shields.io/pypi/v/click2cwl.svg)](https://pypi.org/project/click2cwl)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/click2cwl.svg)](https://pypi.org/project/click2cwl)

Generate Common Workflow Language (CWL) tools, workflows, and input templates
from a Python Click command. Add `dump(ctx)` to your command to support export
options alongside its normal behavior.

Requires Python 3.10 or later:

```console
python -m pip install click2cwl
```

## Documentation

The documentation follows Diátaxis, with a separate path for each kind of task:

| Your goal | Start here |
| --- | --- |
| Learn by building a working example | [Tutorial: export your first command](docs/gettingstarted.md) |
| Install or integrate click2cwl | [How-to guides](docs/index.md#how-to-guides) |
| Look up export options and Python interfaces | [Reference](docs/reference.md) |
| Understand the conversion and its boundaries | [Explanation](docs/explanation.md) |

Read the [documentation website](https://terradue.github.io/click2cwl/) or
browse the [documentation index](docs/index.md) in this repository.
For local checks and packaging, see [Contributing](docs/contributing.md).

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
