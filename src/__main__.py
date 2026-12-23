#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   __main__.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/17 08:58:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 09:52:58 by haranivo           ###   ########.fr      #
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

try:
    from rich.console import Console, Group
    from rich.theme import Theme
    from rich.panel import Panel
    from llm_sdk import Small_LLM_Model
    from . import build_call, ParseError, Generator
    from typing import Any
    import json
    import sys
    from .constant import BANNER, BYE, FINISH
except KeyboardInterrupt:
    print("☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆")
    exit(1)
except Exception as e:
    print(f" An error occured while importing modules: {e}")
    exit(1)

custom_theme = Theme(
    {
        'banner': 'medium_orchid',
        'bye': 'bold cyan',
        'leave': 'blue_violet'
    }
)
console = Console(theme=custom_theme)


# def check_dependances() -> None:
#     """Check dependances."""
#     package = ['rich', 'llm_sdk', 'typing',
#                'json', 'sys']

def main() -> None:
    """Run the entire project."""
    prompts, funcs, path_output = build_call()
    model = Small_LLM_Model()
    gen = Generator(model=model, functions=funcs)
    results: list[dict[str, Any]] = []
    for prompt in prompts:
        fn, text = gen.pick_function(prompt.prompt)
        values, _ = gen.fill_parameters(fn, text)
        results.append({"prompt": prompt.prompt,
                        "name": fn.name,
                        "parameters": values})
    console.print(results)
    console.print(text)

    try:
        path_output.parent.mkdir(parents=True, exist_ok=True)
        with open(path_output, 'w') as f:
            json.dump(results, f, indent=2)
    except PermissionError:
        console.print(f"Can't write in '{path_output}'. Permission denied",
                      file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        raise ParseError("OS error detected", str(e))
    except Exception as e:
        raise ParseError(f"{e}")


if __name__ == "__main__":
    try:
        banner = Group(
                 Panel(BANNER,
                       expand=False,
                       border_style="purple",
                       padding=(1, 2))
        )
        console.print(banner)
        main()
        finish = Group(
                 Panel(FINISH,
                       expand=False,
                       border_style="purple",
                       padding=(1, 2))
        )
        console.print(finish)
    except ParseError as e:
        console.print(e.ferror)
        sys.exit(1)
    except KeyboardInterrupt:
        bye = Group(
            Panel(BYE,
                  expand=False,
                  border_style="cyan",
                  subtitle="☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆",
                  subtitle_align="center",
                  padding=(1, 2))
                )
        console.print(bye)
