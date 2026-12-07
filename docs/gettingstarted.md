# Export your first Click command

In this tutorial you will create a greeting command, export it as a CWL workflow,
and prepare a job input file. You need Python 3.10 or later and
[click2cwl installed](installation.md). Work in an empty directory.

## 1. Create a command

Save the following as `hello.py`:

```python
"""Provide a greeting command with CWL export support."""

import click

from click2cwl import dump


@click.command(
    short_help="Greet someone",
    help="Write a greeting for the supplied name.",
    context_settings={"ignore_unknown_options": True, "allow_extra_args": True},
)
@click.option("--name", required=True, help="Person to greet.")
@click.pass_context
def main(ctx: click.Context, name: str) -> None:
    """Export the command or print a greeting."""
    dump(ctx)
    click.echo(f"Hello, {name}!")


if __name__ == "__main__":
    main()
```

The context settings let Click pass additional export options to `dump(ctx)`.
Placing that call first lets an export finish before the greeting runs.

## 2. Run the application

```console
python hello.py --name Ada
```

You should see:

```text
Hello, Ada!
```

## 3. Export a workflow

```console
python hello.py --name Ada --dump cwl > hello.cwl
```

Open `hello.cwl`. It contains `cwlVersion: v1.0` and a `$graph` with a
`CommandLineTool` and a `Workflow`. The tool has a required `name` input with
`--name` as its command-line prefix. The workflow label is `Greet someone`.
The greeting itself is absent: export mode exits after writing the YAML.

Click still requires `--name` during export, so the invocation supplies `Ada`.
This value does not become a workflow default.

## 4. Prepare job inputs

```console
python hello.py --name Ada --dump params > hello-inputs.yml
```

The file contains:

```yaml
name: <value>
```

Replace `<value>` with `Ada` and save the file. The template uses declared
parameter defaults or placeholders, rather than values supplied on the command
line.

## 5. Export the tool alone

```console
python hello.py --name Ada --dump clt > hello-tool.cwl
```

This file has `class: CommandLineTool` at its root and no workflow graph.

You have now produced both document forms and a job input file. Before running
an exported document with a CWL runner, inspect `baseCommand`: it comes from
Click's command path and does not automatically include the Python interpreter
or package `hello.py`. The execution environment must provide that command.
See [execution boundaries](explanation.md#execution-boundaries) for the details.

Next, use the [how-to guide](how-to.md) to add a container hint, resource
requirements, or metadata. Consult the [reference](reference.md) for all options.
