# From Click declarations to CWL

A Click command already describes much of its input interface: names, types,
defaults, required values, and help text. click2cwl reuses those declarations to
build a CWL interface. This reduces the amount of input metadata an application
author must maintain separately, including for Earth observation applications
packaged for cloud execution.

## Declarations and invocation values

Click first parses and validates an invocation, then calls the application
callback. `dump(ctx)` reads the command declarations and any trailing export
options from that context. When export is requested, it writes YAML and exits
before the remaining callback logic runs.

This ordering explains two behaviors: required arguments must still be supplied
to reach export, and the supplied values do not become job inputs. Parameter
export is a template built from defaults and placeholders. It is not a recording
of an application run. Click callbacks and file-opening behavior may also occur
before `dump(ctx)` gets control.

## Why there are three exports

A `CommandLineTool` describes how to invoke one executable. A workflow describes
how inputs and outputs connect to steps. The `cwl` export combines both in a
graph with one step; `clt` exports only the tool so it can be used independently.
The `params` export supplies a separate starting point for a job's values.

Scattering belongs to the workflow: the step repeats over an array while the
tool's corresponding input remains a single value. Consequently, the parameter
template must be edited to provide the scatter array.

## Execution boundaries

Exporting creates documents; it does not install an application in a container,
run a CWL engine, or verify the generated document with a CWL validator.
`baseCommand` is taken from Click's command path. For a script invoked through
Python, that path need not include `python` or an absolute script location. An
installed console entry point available in the execution environment is a useful
way to make the exported command resolvable.

A Docker hint names an image but does not build it. Likewise, the captured `PATH`
comes from the export environment and may need review for the target runtime.
Review both before executing a generated document.

The output interface is fixed: the tool collects its working directory as
`results`, including captured standard streams. click2cwl does not infer a
specific output schema from application code. Applications needing named output
files or more elaborate workflows must adapt the exported document or compose
it into a larger workflow.

## Mapping boundaries

Click and CWL have different type systems. The exporter maps supported concrete
Click types, but does not preserve every Click validation rule or parameter
combination. For example, numeric ranges become plain numeric types, and a
`click.Path()` becomes a directory unless directories are explicitly disallowed.

Treat the generated document as a starting point for a deployment interface.
Check the [mapping reference](reference.md#click-to-cwl-mapping), inspect the
export, and validate it with your intended CWL tooling before deployment.
