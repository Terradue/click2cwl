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

"""Parse export options and dispatch Click command exports."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import click

from .cltexport import CLTExport
from .cwlexport import CWLExport
from .paramexport import ParamExport


def dump(ctx: click.Context) -> None:
    """Export requested documents and exit when an export was requested."""
    click2cwl = Click2CWL(ctx)

    options: dict[str, type[CWLExport] | type[ParamExport] | type[CLTExport]] = {}

    options["cwl"] = CWLExport
    options["params"] = ParamExport
    options["clt"] = CLTExport

    if click2cwl.exports:
        for export in click2cwl.exports:
            options[export](click2cwl).dump(stdout="to-file" not in click2cwl.extra_params)

        sys.exit(0)

    else:
        return


valid_requirements = ("coresMin", "coresMax", "ramMin", "ramMax")


class Click2CWL:
    """Collect a Click command and its additional CWL export options."""

    def __init__(self, ctx: click.Context) -> None:
        """Read command declarations and trailing export options.

        Raises:
            ValueError: If an export assignment, resource name, or numeric value
                is invalid, or a required export value is missing.
        """
        self.ctx = ctx
        self.extra_params = self._get_extra_params()
        self.executable = self.ctx.command_path
        self.params = self.ctx.command.params

        self.id = self.ctx.command_path
        self.label = self.ctx.command.short_help
        self.doc = self.ctx.command.help

        self._env["PATH"] = self.get_path()

    def _get_extra_params(self) -> dict[str, object]:
        """Parse trailing export options while retaining their public dictionary."""
        self._requirements: dict[str, int] = {}
        self._metadata: dict[str, str] = {}
        self._env: dict[str, str] = {}
        self.exports: list[str] = []
        extra_params: dict[str, object] = {
            "requirements": self._requirements,
            "metadata": self._metadata,
            "env": self._env,
            "dump": self.exports,
        }
        for index in range(0, len(self.ctx.args), 2):
            key = self.ctx.args[index][2:]
            value = self.ctx.args[index + 1] if index + 1 < len(self.ctx.args) else None
            self._store_extra_param(extra_params, key, value)
        return extra_params

    def _store_extra_param(
        self, extra_params: dict[str, object], key: str, value: str | None
    ) -> None:
        """Store a trailing option, validating values needed by CWL exports."""
        if key in {"requirement", "env", "metadata", "dump", "wall-time", "cwl-version"}:
            if value is None:
                raise ValueError(f"Option --{key} requires a value")
            if key in {"requirement", "env", "metadata"}:
                self._store_assignment(key, value)
            elif key == "dump":
                self.exports.append(value)
            else:
                extra_params[key] = int(value) if key == "wall-time" else value
        else:
            extra_params[key] = value

    def _store_assignment(self, key: str, value: str) -> None:
        name, separator, content = value.partition("=")
        if not separator:
            raise ValueError(f"Option --{key} requires NAME=VALUE")
        if key == "requirement":
            if name not in valid_requirements:
                raise ValueError(f"Requirement {name} is not valid")
            self._requirements[name] = int(content)
        elif key == "env":
            self._env[name] = content
        else:
            self._metadata[name] = content

    def get_env_vars(self) -> dict[str, str]:
        """Return environment variables to include in the tool requirements."""
        return self._env

    def get_requirements(self) -> dict[str, int]:
        """Return the requested resource limits."""
        return self._requirements

    def get_metadata(self) -> dict[str, str]:
        """Return metadata supplied through trailing export options."""
        return self._metadata

    def get_docker(self) -> str | None:
        """Return the requested container image, if any."""
        value = self.extra_params.get("docker")
        return value if isinstance(value, str) else None

    def get_cwl_version(self) -> str:
        """Return the explicit version or the version required by tool time limits."""
        value = self.extra_params.get("cwl-version")
        if isinstance(value, str):
            return value
        return "v1.1" if "wall-time" in self.extra_params else "v1.0"

    def get_path(self) -> str:
        """Return the executable search path, including an optional PREFIX bin directory."""
        path = os.environ["PATH"]

        if ";" in path:
            path = os.environ["PATH"].split(";")[1]

        if "PREFIX" in os.environ:
            path = ":".join([str(Path(os.environ["PREFIX"]) / "bin"), path])

        return path

    def get_scatter_param(self) -> str | None:
        """Return the name of the parameter to scatter, if requested."""
        value = self.extra_params.get("scatter")
        return value if isinstance(value, str) else None
