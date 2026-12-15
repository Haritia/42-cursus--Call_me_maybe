#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   __main__.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/17 08:58:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/15 15:11:40 by haranivo           ###   ########.fr      #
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

from llm_sdk import Small_LLM_Model
from pathlib import Path
import sys

false = True
model = Small_LLM_Model()
prompt = """Writing a function that store the descrition from the file in argv[1]
def """

while false:
    tokenized = model.encode(prompt)

    ids = []
    for t in tokenized[0]:
        ids.append(int(t))

    proba = model.get_logits_from_input_ids(ids)
    best = max(range(len(proba)), key=lambda i: proba[i])

    try:
        decode = model.decode(best)
    except Exception:
        decode = "(null)"

    prompt += decode

    print(prompt)
    if decode == '.':
        break
