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

#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests for `click2cwl.cwlparam` module.
"""

import click
import pytest

import click2cwl
from click2cwl.cwlparam import CWLParam


@click.command()
@click.option("--value", type=click.Choice(["A", "B", "C"]), required=True)
def cli_enum(**kwargs: object) -> None: ...


def test_enum_dict() -> None:
    ctx = cli_enum.make_context("cli_enum", ["--value", "A"])
    c2c = click2cwl.Click2CWL(ctx)
    exp = click2cwl.CWLExport(c2c)
    cwl = exp.to_dict()
    graph = cwl["$graph"]
    assert isinstance(graph, list)
    clt, workflow = graph
    assert isinstance(clt, dict)
    assert isinstance(workflow, dict)
    assert clt["inputs"] == {
        "value": {
            "inputBinding": {"position": 1, "prefix": "--value"},
            "type": [{"type": "enum", "symbols": ["A", "B", "C"]}],
        }
    }
    assert workflow["inputs"] == {"value": {"type": [{"type": "enum", "symbols": ["A", "B", "C"]}]}}


@pytest.mark.parametrize(
    ["click_type", "cwl_type"],
    [
        (click.Option(["--test"], type=int), "int"),
        (click.Option(["--test"], type=float), "float"),
        (click.Option(["--test"], type=str), "string"),
        (click.Option(["--test"], type=click.INT), "int"),
        (click.Option(["--test"], type=click.FLOAT), "float"),
        (click.Option(["--test"], type=click.STRING), "string"),
        (click.Option(["--test"], type=click.UUID), "string"),
        (click.Option(["--test"], type=click.DateTime()), "string"),
        (click.Option(["--test"], type=click.Choice([1, 2])), "enum"),
        (click.Option(["--test"], type=click.Path()), "Directory"),
        (click.Option(["--test"], type=click.File()), "File"),
    ],
)
def test_param_mapping(click_type: click.Option, cwl_type: str) -> None:
    param = CWLParam(click_type)
    assert param.get_type() == cwl_type
