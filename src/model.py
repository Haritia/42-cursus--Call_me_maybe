#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   model.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/20 07:34:51 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 08:58:49 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Regrouping blueprints object models."""

try:
    from typing import Any, Literal
    from pydantic import BaseModel, ConfigDict, model_validator
except KeyboardInterrupt:
    print("☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆")
    exit(1)
except Exception as e:
    print(f" An error occured while importing modules: {e}")
    exit(1)

Types = Literal["string", "number", "boolean", "integer"]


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
                    case "integer":
                        if isinstance(self.value, bool):
                            raise ValueError("Boolean is not a valid number")
                        self.value = int(self.value)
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

        return self


class Function_def(BaseModel):
    """Function definition model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    name: str
    description: str | None
    parameters: dict[str, Arguments]
    returns: Arguments | None

    @model_validator(mode='after')
    def check_not_empty(self) -> 'Function_def':
        """Reject in case of empty value."""
        if self.name.strip() == '':
            raise ValueError("'name' cannot be an empty string")
        return self

class Prompt(BaseModel):
    """Prompt model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    prompt: str

    @model_validator(mode='after')
    def validate(self) -> 'Prompt':
        """Reject in case of empty value."""
        if self.prompt.strip() == '':
            raise ValueError("'prompt' cannot be an empty string.")
        return self
