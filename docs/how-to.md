# Integrate and configure exports

These recipes assume an installed click2cwl package and a working Click command.
The command examples use `hello.py` from the [tutorial](gettingstarted.md).

## Add export support to an existing CLI

1. Import `dump` with `from click2cwl import dump`.
2. Set `ignore_unknown_options=True` and `allow_extra_args=True` in the
   `context_settings` of `@click.command`.
3. Set the command's `short_help` and `help` to describe the workflow.
4. Add `@click.pass_context` and a `ctx: click.Context` callback parameter.
5. Call `dump(ctx)` before your application logic.

Give options meaningful `help` text; it becomes the workflow input's label and
documentation. For positional inputs, use `@click.argument`; these receive no
option prefix and have no option help text. See the [type mappings](reference.md#click-to-cwl-mapping)
when choosing parameter types.

Supply all required application inputs when exporting. Click validates them
before calling your callback, including path existence checks and file opening.
Use valid inputs even when the application logic will not run.

## Save separate workflow and parameter files

Use separate invocations with shell redirection to choose filenames:

```console
python hello.py --name Ada --dump cwl > hello.cwl
python hello.py --name Ada --dump params > hello-inputs.yml
```

Edit the parameter template to supply real job values. Avoid combining these
exports into one redirected file: repeated `--dump` options print their YAML
outputs consecutively without document separators.

## Set runtime requirements

```console
python hello.py --name Ada --dump cwl \
  --docker example/hello:1.0 \
  --requirement coresMin=1 --requirement ramMin=512 \
  --env GREETING_LANGUAGE=en --wall-time 300 > hello.cwl
```

Replace `example/hello:1.0` with an image that provides your command. This adds a
Docker hint, resource requirements, an environment variable, and a time limit.
The time limit selects CWL `v1.1` unless you explicitly set `--cwl-version`.
Use a version compatible with the features you export.

## Add workflow metadata

```console
python hello.py --name Ada --dump cwl \
  --metadata 'author=Ada Lovelace' \
  --metadata organization=https://example.org \
  --metadata version=1.0 > hello.cwl
```

Metadata is included in the workflow graph export (`cwl`); it is not included
in the standalone tool or parameter template.

## Scatter a workflow input

To run the tool once per name, export a workflow that scatters the `name` input:

```console
python hello.py --name Ada --dump cwl --scatter name > hello-scatter.cwl
```

Use the Click parameter's Python name, not its `--option` spelling. Prepare a job
input file with an array:

```yaml
name:
  - Ada
  - Grace
```

The generated workflow uses `dotproduct` scatter and returns an array of result
directories. Parameter-template export does not adjust values for scatter, so
supply the array yourself. `--scatter` affects workflow export only.

## Export from Python without exiting

Inside a callback with a Click context, construct an exporter directly:

```python
import click

from click2cwl import Click2CWL, CWLExport


def export_workflow(ctx: click.Context) -> dict[str, object]:
    """Build a workflow document without exiting the application."""
    return CWLExport(Click2CWL(ctx)).to_dict()
```

`Click2CWL` reads the context and its trailing export options. The exporter
returns the document without invoking the application command or calling
`sys.exit`. See the [Python API reference](reference.md#python-api) for other exporters.
