#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   __main__.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/17 08:58:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/19 09:04:26 by haranivo           ###   ########.fr      #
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

# import sys
import json
import argparse
from llm_sdk import Small_LLM_Model
from pathlib import Path
from . import Loading, ParseError
from pydantic import ValidationError
from typing import Any
from rich.console import Console
from rich.theme import Theme
# from rich.panel import Panel


custom_theme = Theme(
    {
        'banner': 'bold italic medium_orchid',
        'bye': 'bold cyan'
    }
)
console = Console(theme=custom_theme)


def parse_arg():
    """Parser for differents flags and assign default file to use."""
    parser = argparse.ArgumentParser(
        description="A LLM function giver"
    )
    parser.add_argument('--functions_definition',
                        type=str,
                        default='data/input/functions_definition.json',
                        help=("function_definition_file, where to get the"
                              "reference functions."))
    parser.add_argument('--input',
                        type=str,
                        default="data/input/function_calling_tests.json",
                        help=("input_file, where to get the input."
                              "configuration to use."))
    parser.add_argument('--output',
                        type=str,
                        default="data/output/function_calls.json",
                        help="output_file, where to write the output.")
    args = parser.parse_args()
    return args


def build_call(show: bool = False) -> tuple[Any, Any]:
    """Return a tuple of Function_Definition and Prompt."""
    try:
        args = parse_arg()
        path_prompt = Path(args.input)
        path_func = Path(args.functions_definition)
        path_output = Path(args.output)

        prompts = Loading.loads_prompt(path_prompt)
        funcs = Loading.loads_functions(path_func)
    except ValidationError as e:
        raise ParseError("During Validation", f"{e.errors()}")
    except OSError as e:
        raise ParseError("OS error detected", e)
    else:
        if show:
            console.print(prompts)
            console.print(funcs)
        # try:
        #     path_output.parent.mkdir(parents=True, exist_ok=True)
        #     with open(path_output, 'w') as f:
        #         json.dump(funcs, f, default=vars, indent=2)
        # except PermissionError:
        #     console.print(f"Can't write in '{path_output}'. Permission denied")
        # except OSError as e:
        #     raise ParseError("OS error detected", e)
    return (prompts, funcs)


def main() -> None:
    pass

def generate(prompts: str, funcs_def: str) -> None:
    """Generate the llm answer based on the prompt"""
    model = Small_LLM_Model()

    prompt_fn_name = f"""Here's a list functions the only you can use:
    {funcs_def}.
    Get the name of the appropriate function corresponding to the following
    requests {prompts}.
    The fuction name corresponding is: \""""

    fn_name = ''

    # i = 20
    while True:
        tokenized = model.encode(prompt_fn_name)

        ids = []
        for t in tokenized[0]:
            ids.append(int(t))

        proba = model.get_logits_from_input_ids(ids)
        best = max(range(len(proba)), key=lambda i: proba[i])

        try:
            decode = model.decode(best)
        except Exception:
            decode = "(null)"
        fn_name += decode
        prompt_fn_name += decode

        print(model.encode(fn_name))
        if '.' in decode:
            break
        # i -= 1
    print(fn_name.strip().rstrip('.'),)


if __name__ == "__main__":
    prompts, funcs = build_call()

    all_prompts_str = "\n".join(p.prompt for p in prompts)
    all_funcs_str = "\n".join(f"{fn.name}: {fn.description}" for fn in funcs)
    prompt = "What is the sum of me and you?"

    generate(prompt, all_funcs_str)
