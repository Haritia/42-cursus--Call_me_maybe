#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   __main__.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/17 08:58:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/21 16:05:01 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""
Run the entire project's programm.

Coordinate input parsing, core processing algorithm, and output
generation.
Usage:
    uv run python -m src [--functions_definition <function_definition_file>]
    [--input <input_file>] [--output <output_file>]
"""


from rich.console import Console, Group
from rich.theme import Theme
from rich.panel import Panel
from llm_sdk import Small_LLM_Model
from . import build_call, ParseError, Generator
from typing import Any
import json
from .constant import BANNER, BYE
# from pathlib import Path
# from . import Loading, ParseError
# from pydantic import ValidationError


custom_theme = Theme(
    {
        'banner': 'bold italic medium_orchid',
        'bye': 'bold cyan'
    }
)
console = Console(theme=custom_theme)


def main() -> None:
    prompts, funcs, path_output = build_call()
    model = Small_LLM_Model()
    gen = Generator(model=model, functions=funcs)
    all_funcs_str = "\n".join(f"{fn.name}: {fn.description}" for fn in funcs)
    answers = []
    for prompt in prompts:
        answers.append(gen.generate(prompt.prompt, all_funcs_str))
    # prompt = "What is the sum of 2 and 4?"
    # name, minutes, seconds = generate(prompt, all_funcs_str)

    print("\033c")
    for answer in answers:
        name = answer
        print(f"Answer: {name}")

    try:
        path_output.parent.mkdir(parents=True, exist_ok=True)
        with open(path_output, 'w') as f:
            json.dump(funcs, f, default=vars, indent=2)
    except PermissionError:
        console.print(f"Can't write in '{path_output}'. Permission denied")
    except OSError as e:
        raise ParseError("OS error detected", str(e))


if __name__ == "__main__":
    try:
        banner = Group(
                 Panel(BANNER,
                       expand=False,
                       border_style="cyan",
                       padding=(1, 2))
        )
        console.print(banner)
        main()
    except ParseError as e:
        console.print(e.ferror)
    except KeyboardInterrupt:
        bloc = Group(
            Panel(BYE,
                  expand=False,
                  border_style="cyan",
                  subtitle="☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆",
                  subtitle_align="center",
                  padding=(1, 2))
                )
        console.print(bloc)
