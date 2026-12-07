"""Translate Click parameter declarations into CWL inputs and example values."""

from __future__ import annotations

import click

AnyParameter = click.Option | click.Argument | click.Parameter


class CWLParam:
    """Adapt a Click parameter for command-line and workflow documents."""

    def __init__(self, click_option: AnyParameter, scatter: bool = False) -> None:
        """Read a Click parameter declaration for export.

        Args:
            click_option: Parameter whose name, type, and defaults are exported.
            scatter: Whether the workflow input represents scattered values.

        Raises:
            ValueError: If the parameter has no name.
            TypeError: If the parameter type has no supported CWL mapping.
        """
        self._option = click_option

        self.name = self._option.name
        if not self.name:
            raise ValueError("CWL inputs require a named Click parameter")
        self.opt = self._option.opts[0]
        self.multiple = self._option.multiple
        self.required = self._option.required
        # help only available in 'Option' (https://github.com/pallets/click/issues/587)
        self.help = self._option.help if isinstance(self._option, click.Option) else None
        self.scatter = scatter
        self.input_type = self.get_type()
        unset_default = getattr(click.core, "UNSET", None)
        self.default: object = (
            None if self._option.default is unset_default else self._option.default
        )

    def to_clt_input(self, position: int) -> dict[str, object]:
        """Return a tool input with its command-line binding position."""
        clt_input: dict[str, object]
        prefix = {"prefix": self.opt} if isinstance(self._option, click.Option) else {}
        binding = {"position": position, **prefix}

        if self.input_type == "enum" and isinstance(self._option.type, click.Choice):
            if self.required:
                clt_input = {
                    "type": [
                        {
                            "type": self.input_type,
                            "symbols": list(self._option.type.choices),
                        }
                    ],
                    "inputBinding": binding,
                }

            else:
                clt_input = {
                    "type": [
                        "null",
                        {
                            "type": self.input_type,
                            "symbols": list(self._option.type.choices),
                        },
                    ],
                    "inputBinding": binding,
                }

        elif self.multiple:
            if self.required:
                clt_input = {
                    "type": {
                        "type": "array",
                        "items": self.get_type(),
                        "inputBinding": binding,
                    }
                }
            else:
                clt_input = {
                    "type": [
                        "null",
                        {
                            "type": "array",
                            "items": self.get_type(),
                            "inputBinding": binding,
                        },
                    ]
                }

        else:
            clt_input = {
                "type": self.get_type(extended=True),
                "inputBinding": binding,
            }

        return clt_input

    def to_workflow_param(self) -> dict[str, object]:
        """Return a workflow input, including help text and any default."""
        workflow_param: dict[str, object]
        help_info = {"label": self.help, "doc": self.help} if self.help else {}

        if self.input_type == "enum" and isinstance(self._option.type, click.Choice):
            if self.required:
                workflow_param = {
                    "type": [
                        {
                            "type": self.input_type,
                            "symbols": list(self._option.type.choices),
                        }
                    ],
                    **help_info,
                }

            else:
                workflow_param = {
                    "type": [
                        "null",
                        {
                            "type": self.input_type,
                            "symbols": list(self._option.type.choices),
                        },
                    ],
                    **help_info,
                }

        else:
            workflow_param = {
                "type": self.get_type(extended=True),
                **help_info,
            }

        if self.default is not None:
            workflow_param["default"] = self.default

        return workflow_param

    def to_param(self) -> object:
        """Return an example value, wrapping paths and repeated inputs as needed."""
        param: object
        if self.input_type in ["Directory", "File"]:
            param = {
                "class": self.input_type,
                "path": "<value>" if self.default is None else self.default,
            }

        else:
            param = "<value>" if self.default is None else self.default

        if self._option.multiple:
            return [param]

        return param

    def get_type(self, extended: bool = False) -> str:
        """Return the CWL type, optionally including cardinality modifiers.

        Raises:
            TypeError: If the Click parameter type has no supported CWL mapping.
        """
        # https://www.commonwl.org/v1.2/CommandLineTool.html#CWLType
        # https://click.palletsprojects.com/en/stable/parameter-types/
        # https://click.palletsprojects.com/en/stable/api/#click-api-types
        cwl_types = {
            click.types.Path: "Directory",
            click.types.File: "File",
            click.types.StringParamType: "string",
            click.types.DateTime: "string",
            click.types.UUIDParameterType: "string",
            click.types.UnprocessedParamType: "string",
            click.types.Choice: "enum",
            click.types.BoolParamType: "boolean",
            click.types.IntParamType: "int",
            click.types.IntRange: "int",
            click.types.FloatParamType: "float",
            click.types.FloatRange: "float",
        }

        option_type = type(self._option.type)
        cwl_type = cwl_types.get(option_type)

        if cwl_type is None:
            raise TypeError(
                f"Unknown CWL type mapping from Click parameter type: [{option_type}]. "
                f"Only the following Click parameter types are supported: {list(cwl_types)}"
            )

        if isinstance(self._option.type, click.Path) and not self._option.type.dir_okay:
            cwl_type = "File"

        if self.scatter:
            return f"{cwl_type}[]"

        if extended:
            if self._option.multiple:
                cwl_type = f"{cwl_type}[]"

            if not self._option.required:
                cwl_type = f"{cwl_type}?"

        return cwl_type
