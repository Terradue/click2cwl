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

"""Build workflow documents from Click commands."""

from __future__ import annotations

from collections import OrderedDict
from typing import TYPE_CHECKING

from .cwlparam import CWLParam

if TYPE_CHECKING:
    from .entry import Click2CWL


class Workflow:
    """Build a CWL workflow connecting command parameters to a single tool step."""

    def __init__(self, click2cwl: Click2CWL) -> None:
        self._wf_class: dict[str, object] = {}

        self.click2cwl = click2cwl

        self._wf_class["id"] = self.click2cwl.id
        self._wf_class["label"] = self.click2cwl.label
        self._wf_class["doc"] = self.click2cwl.doc

        self._wf_class["class"] = "Workflow"

        self._wf_class["outputs"] = [
            {
                "id": "wf_outputs",
                "outputSource": ["step_1/results"],
                "type": {"type": "array", "items": "Directory"},
            }
        ]

        inputs: OrderedDict[str, object] = OrderedDict()
        self._wf_class["inputs"] = inputs
        self._step_inputs: OrderedDict[str, str] = OrderedDict()

        for _index, param in enumerate(self.click2cwl.params):
            if param.name == self.click2cwl.get_scatter_param():
                cwl_param = CWLParam(param, scatter=True)
            else:
                cwl_param = CWLParam(param)

            inputs[cwl_param.name] = cwl_param.to_workflow_param()

            self._step_inputs[cwl_param.name] = cwl_param.name

        if self.click2cwl.get_scatter_param() is not None:
            self._wf_class["outputs"] = [
                {
                    "id": "wf_outputs",
                    "outputSource": ["step_1/results"],
                    "type": {"type": "array", "items": "Directory"},
                }
            ]

            self._wf_class["requirements"] = [{"class": "ScatterFeatureRequirement"}]

            self._wf_class["steps"] = {
                "step_1": {
                    "scatter": self.click2cwl.get_scatter_param(),
                    "scatterMethod": "dotproduct",
                    "in": self._step_inputs,
                    "out": ["results"],
                    "run": "#clt",
                }
            }

        else:
            self._wf_class["outputs"] = [
                {
                    "id": "wf_outputs",
                    "outputSource": ["step_1/results"],
                    "type": "Directory",
                }
            ]

            self._wf_class["steps"] = {
                "step_1": {"in": self._step_inputs, "out": ["results"], "run": "#clt"}
            }

    def to_dict(self) -> dict[str, object]:
        """Return the export document as a dictionary."""
        return self._wf_class
