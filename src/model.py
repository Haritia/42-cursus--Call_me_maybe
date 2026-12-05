#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   model.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/20 07:34:51 by haranivo            #+#    #+#            #
#   Updated: 2026/12/05 01:44:42 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Regrouping blueprints object models."""


from typing import Any, Literal
from pydantic import BaseModel, ConfigDict
# from . import ParseError


Types = Literal["string", "number", "boolean", "list", "dict"]


class Arguments(BaseModel):
    """Arguments model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    type: Types
    value: Any = None

    def model_post_init(self, __context):
        """Type casting value if exist."""
        # try:
        match self.type:
            case "string" if self.value is not None:
                self.value = str(self.value)
            case "number" if self.value is not None:
                self.value = float(self.value)
            case "boolean" if self.value is not None:
                self.value = bool(self.value)
            case "list" if self.value is not None:
                self.value = list(self.value)
            case "dict" if self.value is not None:
                self.value = dict(self.value)
        # except TypeError as e:
        #     raise ParseError("TypeError cought:", f"{e}")


class Function_def(BaseModel):
    """Function definition model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    name: str
    description: str
    parameters: dict[str, Arguments]
    returns: Arguments | None


class Prompt(BaseModel):
    """Prompt model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    prompt: str
