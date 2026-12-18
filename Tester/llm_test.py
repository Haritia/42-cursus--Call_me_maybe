#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   llm_test.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/09 08:43:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/19 00:28:55 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Test here."""


from llm_sdk import Small_LLM_Model  # type: ignore
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.loader import build_call  # type: ignore

prompt = "The color of the sky is"

model = Small_LLM_Model()

prompts, funcs = build_call()

all_func_str = ""

for func in funcs:
    s = f"{func.name}: {func.description}"
    if not all_func_str:
        all_func_str = s
    else:
        all_func_str += "\n" + s

question = "What is the sum of 2 and 3?"

prompt_fn_name = f"""
Those are all available function and their definitions:
{all_func_str}

You are an assistant that help me to get name of the appropriate funnction that match the user question
user question: {question}

It is just a function name so it will be only one string (word) so end it with dot "."

The function name corresponding to the user question is 
"""
print(prompt_fn_name)

i = 0
fn_name = ""
while True:
    valiny = model.encode(prompt_fn_name)

    ids = []
    for v in valiny[0]:
        ids.append(int(v))

    proba = model.get_logits_from_input_ids(ids)
    best = max(range(len(proba)), key=lambda i: proba[i])

    try:
        decode = model.decode([int(best)])
    except Exception:
        decode = "<vide>"

    fn_name += decode
    prompt_fn_name += decode
    if '"' in decode:
        i += 1
    if i >= 2:
        break

print("=>", fn_name.strip().strip('"'))

print(funcs)

