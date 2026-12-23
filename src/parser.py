#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/19 23:41:01 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 07:09:21 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Parsing JSON formated values, and limit as necessary."""

try:
    import json
    from json import JSONDecodeError
    from rich.theme import Theme
    from rich.console import Console
    from rich.markup import escape
    from pydantic import TypeAdapter, ValidationError
    from dataclasses import dataclass
    from . import Function_def, Prompt
except KeyboardInterrupt:
    print("☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆")
    exit(1)
except Exception as e:
    print(f" An error occured while importing modules: {e}")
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
        """Parse error output format."""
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


class Loading:
    """Load the need json formated file."""

    @staticmethod
    def loads_functions(path) -> list[Function_def]:
        """Load the function definition and assign an object."""
        funcs_list_adapter = TypeAdapter(list[Function_def] | Function_def)
        funcs: list[Function_def] = []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            funcs = funcs_list_adapter.validate_python(data)
        except FileNotFoundError:
            raise ParseError(f"The function file '{path}' do not exist sorry.")
        except PermissionError:
            raise ParseError(f"No permission to touch that file '{path}'.")
        except OSError as e:
            raise ParseError(f"OS Error detected. Problem: '{path}'", f"{e}")
        except (UnicodeDecodeError, JSONDecodeError, RecursionError) as e:
            raise ParseError(f"Format not accepted for '{path}'", f"{e}")
        except ValidationError as e:
            loc = ()
            msg = ''
            for err in e.errors():
                loc = err['loc']
                msg = err['msg']
            raise ParseError(f"Cannot validate '{path}'", f" {loc}\n {msg}")
            # raise ParseError(f"Cannot validate '{path}'", f"{e.errors()}")
        # if isinstance(data, list):
        #     for d in data:
        #         funcs.append(Function_def.model_validate(d))
        # else:
        #     funcs.append(Function_def.model_validate(data))

        return funcs

    @staticmethod
    def loads_prompt(path) -> list[Prompt]:
        """Load the prompt configuration file needed."""
        prompts_list_adapter = TypeAdapter(list[Prompt] | Prompt)
        prompts: list[Prompt] = []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, dict):
                data = [data]
            prompts = prompts_list_adapter.validate_python(data)
        except FileNotFoundError:
            raise ParseError(f"The prompt file '{path}' do not exist sorry.")
        except PermissionError:
            raise ParseError(f"No permission to touch that file '{path}'.")
        except OSError as e:
            raise ParseError(f"OS Error detected. Problem: '{path}'", f"{e}")
        except (UnicodeDecodeError, JSONDecodeError, RecursionError) as e:
            raise ParseError(f"Format not accepted for '{path}'", f"{e}")
        except ValidationError as e:
            loc = ()
            msg = ''
            for err in e.errors():
                loc = err['loc']
                msg = err['msg']
            raise ParseError(f"Cannot validate '{path}'", f" {loc}\n {msg}")
            # raise ParseError(f"Cannot validate '{path}'")
        # if isinstance(data, list):
        #     for d in data:
        #         prompts.append(Prompt.model_validate(d))
        # else:
        #     prompts.append(Prompt.model_validate(data))
        return prompts
