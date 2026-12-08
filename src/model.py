#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   model.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/20 07:34:51 by haranivo            #+#    #+#            #
#   Updated: 2026/12/08 16:29:23 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Regrouping blueprints object models."""


from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, model_validator
# from . import ParseError


Types = Literal["string", "number", "boolean"]


class Arguments(BaseModel):
    """Arguments model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    type: Types
    value: Any = None

    @model_validator(mode="after")
    def is_valide(self) -> Arguments:
        """Type casting value if exist."""
        if self.value is None:
            return self
        try:
            if self.value:
                match self.type:
                    case "string":
                        if isinstance(self.value, str):
                            self.value = str(self.value)
                        else:
                            raise ValueError("Cannot cast a non-string to str")
                    case "number":
                        if isinstance(self.value, bool):
                            raise ValueError("Boolean is not a valid number")
                        self.value = float(self.value)
                    case "boolean":
                        if isinstance(self.value, str):
                            if self.value.lower() in ('true', '1'):
                                self.value = True
                            elif self.value.lower() in ('false', '0'):
                                self.value = False
                            else:
                                raise ValueError("Invalid boolean: "
                                                 f"{self.value}")
        except (ValueError, TypeError) as e:
            raise ValueError(f"Invalid value '{self.value}' "
                             f"for type '{self.type}: {e}")

    
    # @model_validator(mode="after")
    # def cast_value(self) -> "Arguments":
    #     """Type casting value if it exists."""
    #     if self.value is None:
    #         return self

    #     try:
    #         match self.type:
    #             case "string":
    #                 # Évite de transformer une liste ou un dict en string si non voulu
    #                 if isinstance(self.value, (dict, list)):
    #                     raise ValueError("Cannot cast dict or list to string")
    #                 self.value = str(self.value)
                
    #             case "number":
    #                 # bool est une sous-classe de int en Python, on l'exclut
    #                 if isinstance(self.value, bool):
    #                     raise ValueError("Boolean is not a valid number")
    #                 self.value = float(self.value)
                
    #             case "boolean":
    #                 if isinstance(self.value, str):
    #                     if self.value.lower() in ("true", "1"):
    #                         self.value = True
    #                     elif self.value.lower() in ("false", "0"):
    #                         self.value = False
    #                     else:
    #                         raise ValueError(f"Invalid boolean string: {self.value}")
    #                 elif isinstance(self.value, (int, float)):
    #                     self.value = bool(self.value)
    #                 elif not isinstance(self.value, bool):
    #                     raise ValueError("Cannot cast to boolean")
                
    #             case "list":
    #                 if isinstance(self.value, (str, dict)):
    #                     raise ValueError("Cannot cast string or dict to list")
    #                 self.value = list(self.value)
                
    #             case "dict":
    #                 if not isinstance(self.value, dict):
    #                     raise ValueError("Value must be a dict")
    #                 self.value = dict(self.value)

        # except (ValueError, TypeError) as e:
        #     # On lève une ValueError : Pydantic la convertira en ValidationError
        #     raise ValueError(f"Invalid value '{self.value}' for type '{self.type}': {e}") from e

        return self
 

    # def model_post_init(self, __context):
    #     """Type casting value if exist."""
    #     match self.type:
    #         case "string" if self.value is not None:
    #             self.value = str(self.value)
    #         case "number" if self.value is not None:
    #             self.value = float(self.value)
    #         case "boolean" if self.value is not None:
    #             self.value = bool(self.value)
    #         case "list" if self.value is not None:
    #             self.value = list(self.value)
    #         case "dict" if self.value is not None:
    #             self.value = dict(self.value)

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
