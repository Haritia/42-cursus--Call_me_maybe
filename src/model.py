#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   model.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/20 07:34:51 by haranivo            #+#    #+#            #
#   Updated: 2026/12/02 10:51:02 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Regrouping blueprints object models."""


from typing import Any, Literal
from pydantic import BaseModel, ConfigDict


Types = Literal["string", "number", "boolean", "list", "dict", "None"]


class Arguments(BaseModel):
    """Arguments model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    type: Types
    value: Any = None

    def model_post_init(self, __context):
        """Type casting value if exist."""
        match self.type:
            case "string" if self.value is not None:
                self.value = str(self.value)
            case "number" if self.value is not None:
                self.value = float(self.value)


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
