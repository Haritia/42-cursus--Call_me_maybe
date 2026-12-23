#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   loader.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/15 14:21:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 20:49:44 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Load the required."""

try:
    import argparse
    from . import Loading, ParseError
    from pydantic import ValidationError
    from typing import Any
    from pathlib import Path
except KeyboardInterrupt:
    print("☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆")
    exit(1)
except Exception as e:
    print(f" An error occured while importing modules: {e}")
    exit(1)


def parse_arg() -> argparse.Namespace:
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


def build_call(show: bool = False) -> tuple[Any, ...]:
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
        raise ParseError("OS error detected", str(e))

    return (prompts, funcs, path_output)
