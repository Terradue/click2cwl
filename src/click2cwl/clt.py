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

"""Build command-line tool documents from Click commands."""

from __future__ import annotations

from collections import OrderedDict
from typing import TYPE_CHECKING

from .cwlparam import CWLParam

if TYPE_CHECKING:
    from .entry import Click2CWL


class CommandLineTool:
    """Build a CWL command-line tool from command parameters and export options."""

    def __init__(self, click2cwl: Click2CWL) -> None:
        self._clt_class: dict[str, object] = {}
        self.click2cwl = click2cwl

        self._clt_class["id"] = "clt"

        if self.click2cwl.get_docker() is not None:
            self._clt_class["hints"] = {
                "DockerRequirement": {"dockerPull": self.click2cwl.get_docker()}
            }

        self._clt_class["class"] = "CommandLineTool"
        self._clt_class["baseCommand"] = self.click2cwl.executable
        self._clt_class["stdout"] = "std.out"
        self._clt_class["stderr"] = "std.err"

        self._clt_class["outputs"] = {
            "results": {"outputBinding": {"glob": "."}, "type": "Directory"}
        }

        self._clt_class["stdout"] = "std.out"
        self._clt_class["stderr"] = "std.err"

        env_vars = self.click2cwl.get_env_vars()

        requirements: dict[str, object] = {
            "ResourceRequirement": self.click2cwl.get_requirements(),
            "EnvVarRequirement": {"envDef": env_vars},
        }

        if "wall-time" in self.click2cwl.extra_params:
            requirements["ToolTimeLimit"] = {"timelimit": self.click2cwl.extra_params["wall-time"]}

        self._clt_class["requirements"] = requirements
        inputs: OrderedDict[str, object] = OrderedDict()
        self._clt_class["inputs"] = inputs

        for index, param in enumerate(self.click2cwl.params):
            cwl_param = CWLParam(param)

            inputs[cwl_param.name] = cwl_param.to_clt_input(position=index + 1)

    def to_dict(self) -> dict[str, object]:
        """Return the export document as a dictionary."""
        return self._clt_class
