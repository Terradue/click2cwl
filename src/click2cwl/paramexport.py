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

"""Serialize example parameter values for Click commands."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import yaml

from .cwlparam import CWLParam

if TYPE_CHECKING:
    from .entry import Click2CWL


class ParamExport:
    """Export example values for the inputs of a Click command."""

    def __init__(self, click2cwl: Click2CWL) -> None:
        self._params: dict[str, object] = {}
        self.click2cwl = click2cwl

        for _index, param in enumerate(self.click2cwl.params):
            cwl_param = CWLParam(param)

            self._params[cwl_param.name] = cwl_param.to_param()

    def to_dict(self) -> dict[str, object]:
        """Return the export document as a dictionary."""
        return self._params

    def dump(self, stdout: bool = True) -> None:
        """Write YAML to standard output or to a file named after the command."""
        if stdout:
            print(yaml.dump(self._params))

        else:
            with Path(f"{self.click2cwl.id}.cwl").open("w") as file:
                yaml.dump(self._params, file)
