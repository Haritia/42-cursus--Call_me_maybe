#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/19 23:41:01 by haranivo            #+#    #+#            #
#   Updated: 2026/12/24 02:27:31 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Parsing JSON formated values, and limit as necessary."""

try:
    import json
    from json import JSONDecodeError
    from pathlib import Path
    from rich.theme import Theme
    from rich.console import Console
    from rich.markup import escape
    from pydantic import BaseModel, TypeAdapter, ValidationError
    from pydantic.dataclasses import dataclass
    from . import Function_def, Prompt
except KeyboardInterrupt:
    print("☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆")
    exit(1)
except Exception as e:
    print(f"[parser.py] Import failed: {type(e).__name__}: {e}\n"
          "Run 'uv sync', then try again.")
    exit(1)

custom_theme = Theme(
    {
        'error': 'bold red',
        'message': 'italic red',
        'details': "purple"
    }
)

console = Console(theme=custom_theme)


@dataclass
class ParseError(Exception):
    """Customize error for parsing."""

    message: str
    details: str = ""

    def __post_init__(self) -> None:
        """Escape the texts and build the Rich error message.

        The result is stored in ``ferror``.
        """
        self.message = escape(self.message)
        if self.details:
            self.details = escape(self.details)
            self.ferror = (
                f"[error]Oops error[/]: [message]{self.message}[/]"
                f"\n\n[details]=> {self.details}[/]"
            )
        else:
            self.ferror = f"[error]Oops error[/]: [message]{self.message}[/]"
        super().__init__(self.ferror)


class Loading(BaseModel):
    """Load the need json formated file."""

    @staticmethod
    def loads_functions(path: Path) -> list[Function_def]:
        """Load and validate the function definitions.

        Args:
            path: Path of the functions definition JSON file.

        Returns:
            The non-empty list of validated functions.
        """
        funcs_list_adapter = TypeAdapter(list[Function_def])
        funcs: list[Function_def] = []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            funcs = funcs_list_adapter.validate_python(data)
            if not funcs:
                raise ParseError(f"404: No function found in '{path}'",
                                 "The list must not be empty.")
            names = [f.name for f in funcs]
            if len(names) != len(set(names)):
                raise ParseError(f"Duplicate function name in '{path}'",
                                 "Each 'name' must be unique.")
        except FileNotFoundError:
            raise ParseError(f"404: File not found: '{path}'",
                             "Check the path given on the command line.")
        except PermissionError:
            raise ParseError(f"Permission denied: '{path}'",
                             "Check the read rights of the file.")
        except OSError as e:
            raise ParseError(f"Cannot read '{path}'", f"{e.strerror}")
        except (UnicodeDecodeError, JSONDecodeError, RecursionError) as e:
            raise ParseError(f"Format not accepted for '{path}'", f"{e}")
        except (ValidationError, RecursionError) as e:
            if isinstance(e, ValidationError):
                details = "\n".join(
                    f"{err['loc']}: {err['msg']}" for err in e.errors())
                raise ParseError(f"Wrong structure in '{path}'", details)
            raise ParseError(f"Invalid JSON in '{path}'", f"{e}")

        return funcs

    @staticmethod
    def loads_prompt(path: Path) -> list[Prompt]:
        """Load the prompt configuration file needed."""
        """Load and validate the prompts.

        Args:
            path: Path of the prompts JSON file. It holds a list of prompts,
                or a single prompt object.

        Returns:
            The non-empty list of validated prompts.
        """
        prompts_list_adapter = TypeAdapter(list[Prompt])
        prompts: list[Prompt] = []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, dict):
                data = [data]
            prompts = prompts_list_adapter.validate_python(data)
            if not prompts:
                raise ParseError(f"404: No prompt found in '{path}'",
                                 "The list must not be empty.")
        except FileNotFoundError:
            raise ParseError(f"404: File not found: '{path}'",
                             "Check the path given on the command line.")
        except PermissionError:
            raise ParseError(f"Permission denied: '{path}'",
                             "Check the read rights of the file.")
        except OSError as e:
            raise ParseError(f"Cannot read '{path}'", f"{e.strerror}")
        except (UnicodeDecodeError, JSONDecodeError, RecursionError) as e:
            raise ParseError(f"Format not accepted for '{path}'", f"{e}")
        except (ValidationError, RecursionError) as e:
            if isinstance(e, ValidationError):
                details = "\n".join(
                    f"{err['loc']}: {err['msg']}" for err in e.errors())
                raise ParseError(f"Wrong structure in '{path}'", details)
            raise ParseError(f"Invalid JSON in '{path}'", f"{e}")
        return prompts
