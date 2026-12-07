# Reference

This page describes the current implementation's export interface.

## Export options

These options are consumed by `dump(ctx)` from Click's extra arguments. They do
not appear automatically in the application's `--help` output. Write options as
separate tokens (`--dump cwl`, not `--dump=cwl`) after application arguments.

| Option | Value | Effect |
| --- | --- | --- |
| `--dump` | `cwl`, `clt`, or `params` | Select an export; may be repeated. |
| `--docker` | Image reference | Add a `DockerRequirement` hint to the tool. |
| `--requirement` | `NAME=INTEGER` | Add a resource requirement; may be repeated. Names: `coresMin`, `coresMax`, `ramMin`, `ramMax`. |
| `--env` | `NAME=VALUE` | Add an environment variable; may be repeated. |
| `--wall-time` | Integer seconds | Add `ToolTimeLimit`; choose `v1.1` unless a version is explicit. |
| `--cwl-version` | Version string | Set `cwlVersion` explicitly; defaults to `v1.0` without a time limit. |
| `--metadata` | `NAME=VALUE` | Add workflow metadata; may be repeated. Recognized names: `author`, `organization`, `version`. |
| `--scatter` | Click parameter name | Scatter one workflow input using `dotproduct`. |
| `--to-file` | No value; place last | Write to `<command-path>.cwl` instead of standard output. |

Resource integers are passed through to CWL. The parser does not check whether
minimum and maximum values are consistent. Assignment values may contain `=`;
only the first `=` separates the name from its value.

`--to-file` must be last because extra arguments are parsed in pairs. All
exporters, including `params`, use the same `.cwl` filename and overwrite an
existing file. Multiple exports with `--to-file` therefore overwrite each other.
Use separate invocations and redirection to retain all outputs.

The tool environment includes the exporting process's `PATH`, with a `PREFIX/bin`
entry prepended when `PREFIX` is set. This calculated value replaces any
`--env PATH=...` assignment.

## Click-to-CWL mapping

| Click declaration | CWL representation |
| --- | --- |
| `click.Path()` | `Directory` |
| `click.Path(dir_okay=False)` | `File` |
| `click.File()` | `File` |
| `str` / `click.STRING` | `string` |
| `click.DateTime()`, `click.UUID`, `click.UNPROCESSED` | `string` |
| `click.Choice(...)` | `enum` with declared symbols |
| `bool` / `click.BOOL` | `boolean` |
| `int` / `click.INT`, `click.IntRange(...)` | `int` |
| `float` / `click.FLOAT`, `click.FloatRange(...)` | `float` |

Type lookup uses the concrete Click type. Unsupported types, including custom
subclasses without a mapping, raise `TypeError`. Range constraints and date/time
formats are not translated into additional CWL validation.

For non-enum inputs, `multiple=True` produces an array, and `required=False`
makes the input nullable. Choice inputs use a separate enum representation;
repeated choices do not receive the general array conversion. Positional
`nargs` cardinality is not translated into an array by this mapping.

Tool inputs use declaration order for binding positions. Options use their first
declared spelling as the prefix; arguments have no prefix. Workflow inputs use
Click parameter names. Option help supplies input `label` and `doc`; command
`short_help` and `help` supply workflow `label` and `doc`.

Declared non-`None` defaults are copied into workflow inputs. Parameter templates
use defaults or `"<value>"`, wrap file and directory values in `class`/`path`
mappings, and wrap `multiple=True` values in a list. They do not serialize the
current invocation's values or adapt to scatter.

## Generated documents

| Export | Structure |
| --- | --- |
| `cwl` | Metadata, `cwlVersion`, and a `$graph` containing tool `clt` and a workflow named after the Click command path. |
| `clt` | A standalone `CommandLineTool` with `cwlVersion`. |
| `params` | A mapping from parameter names to defaults or placeholders. |

The tool's `baseCommand` is the Click command path. Standard output and error
are captured in `std.out` and `std.err`. The `results` output is a `Directory`
with glob `.`. The workflow runs `#clt` in `step_1` and exposes `wf_outputs` as a
directory, or an array of directories when scattering.

## Python API

| Import | Interface |
| --- | --- |
| `from click2cwl import dump` | `dump(ctx: click.Context) -> None` |
| `from click2cwl import Click2CWL` | `Click2CWL(ctx: click.Context)` collects declarations and export options. |
| `from click2cwl import CWLExport` | `CWLExport(click2cwl: Click2CWL)` builds the workflow graph. |
| `from click2cwl.cltexport import CLTExport` | `CLTExport(click2cwl: Click2CWL)` builds the standalone tool. |
| `from click2cwl import ParamExport` | `ParamExport(click2cwl: Click2CWL)` builds the input template. |

Each exporter provides `to_dict() -> dict[str, object]` and
`dump(stdout: bool = True) -> None`. `dump(stdout=False)` writes to the shared
filename described above. `to_dict()` returns the exporter's stored dictionary;
it does not return a defensive copy.

The top-level `dump(ctx)` returns when no export is requested. After requested
exports it raises `SystemExit(0)`. Invalid assignments, unsupported resource
names, missing required export values, and invalid integer values raise
`ValueError`. Unsupported export names raise `KeyError`. Unsupported parameter
types raise `TypeError` when the export is constructed.
