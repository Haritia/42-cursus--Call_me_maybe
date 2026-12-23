#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   __main__.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/17 08:58:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 19:19:11 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Run the entire project's programm.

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
    import time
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

DURATIONS = []

CLEAR = "\033c"


def main() -> None:
    """Run the entire project."""
    prompts, funcs, path_output = build_call()
    model = Small_LLM_Model()
    gen = Generator(model=model, functions=funcs)
    results: list[dict[str, Any]] = []
    for prompt in prompts:
        fn, text = gen.pick_function(prompt.prompt)
        values = gen.fill_parameters(fn, text)
        results.append({"prompt": prompt.prompt,
                        "name": fn.name,
                        "parameters": values})
    console.print(results)

    try:
        path_output.parent.mkdir(parents=True, exist_ok=True)
        with open(path_output, 'w') as f:
            json.dump(results, f, indent=2)
    except PermissionError:
        Console(stderr=True).print(f"Can't write in '{path_output}'.",
                                   " Permission denied")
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
        print(CLEAR)
        console.print(banner)
        debut = time.perf_counter()
        main()
        duration = time.perf_counter() - debut
        minutes, seconds = divmod(duration, 60)
        finish = Group(
                 Panel(FINISH,
                       expand=False,
                       border_style="purple",
                       subtitle="꧁꧁𝓖𝓮𝓷𝓮𝓻𝓪𝓽𝓲𝓸𝓷 𝓬𝓸𝓶𝓹𝓵𝓮𝓽𝓮𝓭. 𝓣𝓱𝓪𝓷𝓴 𝔂𝓸𝓾꧂꧂",
                       subtitle_align="right",
                       padding=(1, 2))
        )
        console.print("[bold]Total running time: [/]",
                      f"{minutes}min {seconds:.2f}s")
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
        console.print("", bye)
