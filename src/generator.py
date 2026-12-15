#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   generator.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/15 17:15:17 by haranivo            #+#    #+#            #
#   Updated: 2026/12/15 17:40:17 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Generate the llm answer depending the prompt."""

from llm_sdk import Small_LLM_Model
from src.main import build_call  # type: ignore


def generate(prompts: str, funcs_def: str) -> None:
    """Generate the llm answer based on the prompt"""
    model = Small_LLM_Model()

    prompt_fn_name = f"""Here's a list functions the only you can use:
    {funcs_def}.
    Get the name of the appropriate function corresponding to the following
    requests {prompts}.
    The fuction name corresponding is: """

    fn_name = ''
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

        if decode == '.':
            break
    print(fn_name)


if __name__ == "__main__":
    prompts, funcs = build_call()

    all_prompts_str = "\n".join(p.prompt for p in prompts)
    all_funcs_str = "\n".join(f"{fn.name}: {fn.description}" for fn in funcs)

    generate(all_prompts_str, all_prompts_str)
