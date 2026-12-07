from pathlib import Path

import click
import pytest
import yaml

from click2cwl import Click2CWL, CWLExport, ParamExport
from click2cwl.cltexport import CLTExport
from click2cwl.cwl_constructor import CwlCreator
from click2cwl.cwlparam import CWLParam


def export_context(args: list[str]) -> click.Context:
    """Construct an export context without running a command callback."""
    command = click.Command(
        "example",
        params=[click.Option(["--value"], type=str, default="sample")],
        help="Example command",
    )
    context = click.Context(command, info_name="example")
    context.args = args
    return context


def test_extra_options_preserve_values_and_types() -> None:
    command = Click2CWL(
        export_context(
            [
                "--requirement",
                "coresMin=2",
                "--env",
                "QUERY=a=b",
                "--metadata",
                "author=Example",
                "--docker",
                "example:latest",
                "--scatter",
                "value",
                "--wall-time",
                "60",
                "--dump",
                "cwl",
                "--dump",
                "params",
                "--to-file",
            ]
        )
    )
    assert command.get_requirements() == {"coresMin": 2}
    assert command.get_env_vars()["QUERY"] == "a=b"
    assert "PATH" in command.get_env_vars()
    assert command.get_metadata() == {"author": "Example"}
    assert command.get_docker() == "example:latest"
    assert command.get_scatter_param() == "value"
    assert command.get_cwl_version() == "v1.1"
    expected_wall_time = 60
    assert command.extra_params["wall-time"] == expected_wall_time
    assert command.extra_params["dump"] == ["cwl", "params"]
    assert command.extra_params["to-file"] is None


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--env"], "requires a value"),
        (["--env", "invalid"], "requires NAME=VALUE"),
        (["--requirement", "unknown=1"], "is not valid"),
        (["--requirement", "coresMin=invalid"], "invalid literal"),
    ],
)
def test_invalid_export_options(args: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        Click2CWL(export_context(args))


@pytest.mark.parametrize("exporter", [CWLExport, CLTExport, ParamExport])
def test_export_yaml_round_trip(
    exporter: type[CWLExport] | type[CLTExport] | type[ParamExport],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    command = Click2CWL(export_context(["--metadata", "author=Example"]))
    document = exporter(command)
    document.dump()
    assert yaml.safe_load(capsys.readouterr().out) == document.to_dict()
    document.dump(stdout=False)
    assert yaml.safe_load((tmp_path / "example.cwl").read_text()) == document.to_dict()


def test_explicit_cwl_version_overrides_time_limit_version() -> None:
    command = Click2CWL(export_context(["--wall-time", "60", "--cwl-version", "v1.2"]))
    assert CWLExport(command).to_dict()["cwlVersion"] == "v1.2"
    assert CLTExport(command).to_dict()["cwlVersion"] == "v1.2"


def test_legacy_constructor_default_does_not_scatter() -> None:
    context = export_context([])
    context.params = {"value": "sample"}
    creator = CwlCreator(context)
    assert creator.get_clt()["inputs"] == [
        {"inp1": {"inputBinding": {"position": 1, "prefix": "--value"}, "type": "string?"}}
    ]
    assert creator.get_workflow()["steps"] == {
        "node_1": {"in": {"inp1": "value"}, "out": "results", "run": "#clt"}
    }


def test_legacy_constructor_rejects_boolean_scatter() -> None:
    with pytest.raises(ValueError, match="must be a mapping"):
        CwlCreator(export_context([]), scatter=True)


def test_unnamed_parameters_are_rejected() -> None:
    with pytest.raises(ValueError, match="require a named"):
        CWLParam(click.Option([], expose_value=False))
