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

"""Build optional schema.org metadata for exported workflows."""

from __future__ import annotations

from types import SimpleNamespace


class WorkflowMetadata(SimpleNamespace):
    """Store user-supplied workflow metadata and serialize recognized fields."""

    def __init__(self, **kwargs: str) -> None:
        self._fields = {**kwargs}

        super().__init__(**self._fields)

    def to_dict(self) -> dict[str, object]:
        """Return namespace declarations and recognized metadata fields."""
        metadata: dict[str, object] = {}
        metadata["$namespaces"] = {"s": "https://schema.org/"}
        metadata["schemas"] = ["http://schema.org/version/9.0/schemaorg-current-http.rdf"]

        if "author" in self._fields:
            metadata["s:author"] = [{"class": "s:Person", "s:name": self.author}]

        if "organization" in self._fields:
            metadata["s:organization"] = [{"class": "s:Organization", "s:url": self.organization}]

        if "version" in self._fields:
            metadata["s:softwareVersion"] = self.version

        return metadata
