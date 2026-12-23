#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   model.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/20 07:34:51 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 21:46:20 by haranivo           ###   ########.fr      #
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
    print(f"[model.py] Import failed: {type(e).__name__}: {e}\n"
          "Run 'uv sync', then try again.")
    exit(1)

Types = Literal["string", "number", "boolean", "integer"]


class Arguments(BaseModel):
    """Arguments model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    type: Types
    value: Any = None


class Function_def(BaseModel):
    """Function definition model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    name: str
    description: str | None
    parameters: dict[str, Arguments]
    returns: Arguments | None

    @model_validator(mode='after')
    def check_not_empty(self) -> 'Function_def':
        """Reject a function whose name is empty or only spaces.

        Returns:
            The validated instance.
        """
        if self.name.strip() == '':
            raise ValueError("'name' cannot be an empty string")
        return self


class Prompt(BaseModel):
    """Prompt model."""

    model_config = ConfigDict(extra='forbid', strict=True)
    prompt: str

    @model_validator(mode='after')
    def check_not_empty(self) -> 'Prompt':
        """Reject a prompt that is empty or only spaces.

        Returns:
            The validated instance.
        """
        if self.prompt.strip() == '':
            raise ValueError("'prompt' cannot be an empty string.")
        return self
