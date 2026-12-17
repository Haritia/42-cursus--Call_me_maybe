#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   generator.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/15 17:15:17 by haranivo            #+#    #+#            #
#   Updated: 2026/12/17 08:13:18 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Generate the llm answer depending the prompt."""

from llm_sdk import Small_LLM_Model
from pathlib import Path
import sys
import time

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
from src import build_call  # type: ignore


durations = []

def generate(prompts: str, funcs_def: str) -> tuple[str, int, float]:
    """Generate the llm answer based on the prompt"""
    model = Small_LLM_Model()

    prompt_fn_name = f"""Here's a list functions the only you can use with its
    description: {funcs_def}.
    Get the name of the appropriate function corresponding to the following
    requests {prompts}.
    If you don't find the answer just write:
    'No appropriate function find'.
    The fuction name corresponding is: """

    fn_name = ''
    while True:
        debut = time.perf_counter()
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

        durations.append(time.perf_counter() - debut)
        if '.' in decode:
            break
    total_time = sum(durations)
    minutes, seconds = divmod(total_time, 60)
    minutes = int(minutes)
    seconds = round(seconds, 2)
    fn_name = fn_name.strip().rstrip('.')
    return (fn_name, minutes, seconds)

if __name__ == "__main__":
    try:
        prompts, funcs = build_call()

        all_funcs_str = "\n".join(f"{fn.name}: {fn.description}" for fn in funcs)
        answers = []
        for prompt in prompts:
            name, minutes, seconds = generate(prompt.prompt, all_funcs_str)
            answers.append((name, minutes, seconds))

        print("\033c")
        for answer in answers:
            name, minutes, seconds = answer
            print(f"Answer: {name}")
            print(f"Total: {minutes}min {seconds}s")
        # generate("Reverse the string 'hello'", all_funcs_str)
    except KeyboardInterrupt:
        print("Do not interrupt please")
        sys.exit(1)
