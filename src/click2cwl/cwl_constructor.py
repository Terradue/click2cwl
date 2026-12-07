# Copyright 2020 Terradue
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Provide the legacy Click-to-CWL document builder."""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path

import click
import yaml


class CwlCreator:
    """Build legacy CWL documents and parameter files from a Click context."""

    def __init__(
        self,
        ctx: click.Context,
        docker: str | None = None,
        requirements: Mapping[str, int] | None = None,
        env: Mapping[str, str] | None = None,
        scatter: Mapping[str, object] | bool | None = False,
    ) -> None:
        self._full_cwl_content: dict[str, object] = {}
        self._clt_class: dict[str, object] = {}
        self._workflow_class: dict[str, object] = {}
        self._graph: list[dict[str, object]] = []
        self._full_cwl_content["$graph"] = self._graph
        self._clt_inputs: list[dict[str, object]] = []
        self._full_cwl_content["cwlVersion"] = "v1.0"
        self.command_names = [name for name, value in ctx.params.items() if value is not None]
        self.option_list = ctx.command.params
        self.ctx = ctx
        self.create_clt(self.ctx, docker, requirements, env)
        self.create_workflow_class(self.ctx, scatter)

    def create_clt(
        self,
        ctx: click.Context,
        docker: str | None,
        requirements: Mapping[str, int] | None,
        env: Mapping[str, str] | None,
    ) -> None:
        """Append a legacy command-line tool to the exported graph."""
        self._clt_class["id"] = "clt"

        for index, name in enumerate(self.command_names):
            option = self.option_list[index]
            input_type = self.get_input_type(option)
            parameter: dict[str, object] = {
                "inputBinding": {"position": index + 1, "prefix": "--" + name},
                "type": input_type,
            }
            if isinstance(option.type, click.Choice):
                symbols = list(option.type.choices)
                if option.required:
                    parameter["type"] = ["null", {"type": input_type}, {"symbols": symbols}]
                else:
                    parameter["symbols"] = symbols
            self.set_clt_inputs({f"inp{index + 1}": parameter})

        if docker is not None:
            self._clt_class["hints"] = {"DockerRequirement": {"dockerPull": docker}}

        self._clt_class["baseCommand"] = ctx.command_path
        self._clt_class["class"] = "CommandLineTool"
        self._clt_class["stderr"] = "std.err"
        self._clt_class["stdout"] = "std.out"
        self._clt_class["outputs"] = {
            "results": {"outputBinding": {"glob": "."}, "type": "Directory"}
        }
        self._clt_class["stdout"] = "std.out"
        self._clt_class["stderr"] = "std.err"

        env_vars = {"PATH": self.get_path()}

        if "PREFIX" in os.environ:
            env_vars["PREFIX"] = os.environ["PREFIX"]

        if env is None:
            self._clt_class["requirements"] = {
                "ResourceRequirement": requirements if requirements else {},
                "EnvVarRequirement": {"envDef": env_vars},
            }
        else:
            self._clt_class["requirements"] = {
                "ResourceRequirement": requirements if requirements else {},
                "EnvVarRequirement": {"envDef": [env_vars, env]},
            }

        self._graph.append(self._clt_class)

    def create_workflow_class(
        self, ctx: click.Context, scatter: Mapping[str, object] | bool | None = None
    ) -> None:
        """Append a workflow, optionally enabling scatter for the first input.

        Raises:
            ValueError: If scatter is True instead of a mapping of requirements.
        """
        self._workflow_class["class"] = "Workflow"
        self._workflow_class["doc"] = ctx.command.help
        self._workflow_class["label"] = ctx.command.get_short_help_str()
        self._workflow_class["id"] = ctx.command_path
        inputs: dict[str, object] = {}
        self._workflow_class["inputs"] = inputs
        for index, name in enumerate(self.command_names):
            option = self.option_list[index]
            parameter: dict[str, object] = {"type": str(self.get_input_type(option))}
            if isinstance(option.type, click.Choice):
                parameter["symbols"] = list(option.type.choices)
            else:
                parameter.update(doc=name + " doc", label=name + " label")
            inputs[name] = parameter

        self._workflow_class["outputs"] = {
            "id": "wf_outputs",
            "outputSource": "node_1/results",
            "type": "Directory",
        }

        input_counter = {}
        for i in range(len(self.command_names)):
            input_counter["inp" + str(i + 1)] = str(self.command_names[i])
        step: dict[str, object] = {"in": input_counter, "out": "results", "run": "#clt"}
        self._workflow_class["steps"] = {"node_1": step}

        if scatter is True:
            raise ValueError("Scatter requirements must be a mapping")
        if isinstance(scatter, Mapping):
            resource_requirements: list[object] = [{"class": "ScatterFeatureRequirement"}]
            resource_requirements.extend(scatter)
            self._workflow_class["requirements"] = resource_requirements
            step["scatter"] = "inp1"
            step["scatterMethod"] = "dotproduct"

        self._graph.append(self._workflow_class)

    def dump_cwl_file(self) -> None:
        """Write the graph to a CWL file named after the command."""
        with Path(self.ctx.command_path + ".cwl").open("w") as file:
            yaml.dump(self._full_cwl_content, file)

    def dump_params_file(self) -> None:
        """Write current command arguments to a YAML parameter file."""
        with Path(self.ctx.command_path + ".yml").open("w") as file:
            for i in range(len(self.command_names)):
                if "File" in (self.get_input_type(self.option_list[i]) or ""):
                    yaml.dump(
                        {
                            self.command_names[i]: {
                                "class": "File",
                                "path": self.ctx.params[self.command_names[i]].name,
                            }
                        },
                        file,
                    )
                else:
                    yaml.dump(
                        {self.command_names[i]: self.ctx.params[self.command_names[i]]},
                        file,
                    )

    def dump(self, type_of_file: str) -> None:
        """Write the requested cwl or params export; ignore other formats."""
        if type_of_file == "cwl":
            self.dump_cwl_file()
        elif type_of_file == "params":
            self.dump_params_file()

    def get_input_type(self, ctx: click.Parameter) -> str | None:
        """Return a legacy CWL type or None for unsupported Click types."""
        if isinstance(ctx.type, click.File):
            cwl_type = "File"
        elif isinstance(ctx.type, click.Path):
            cwl_type = "Directory"
        elif ctx.type == click.STRING:
            cwl_type = "string"
        elif isinstance(ctx.type, click.Choice):
            return "enum"
        else:
            return None

        if ctx.multiple and ctx.required:
            return f"{cwl_type}[]"
        if not ctx.required:
            return f"{cwl_type}?"
        return cwl_type

    def set_clt_inputs(self, inputs: dict[str, object]) -> None:
        """Append an input declaration to the legacy tool input list."""
        self._clt_inputs.append(inputs)
        self._clt_class["inputs"] = self._clt_inputs

    def get_path(self) -> str:
        """Return the executable search path with any PREFIX bin directory."""
        path = os.environ["PATH"]
        if ";" in path:
            path = os.environ["PATH"].split(";")[1]
        if "PREFIX" in os.environ:
            path = ":".join([str(Path(os.environ["PREFIX"]) / "bin"), path])
        return path

    def get_workflow(self) -> dict[str, object]:
        """Return the legacy workflow document."""
        return self._workflow_class

    def get_clt(self) -> dict[str, object]:
        """Return the legacy command-line tool document."""
        return self._clt_class
