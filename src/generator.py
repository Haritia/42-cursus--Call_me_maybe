#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   generator.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/15 17:15:17 by haranivo            #+#    #+#            #
#   Updated: 2026/12/19 00:51:48 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Generate the llm answer depending the prompt."""

from dataclasses import dataclass
from llm_sdk import Small_LLM_Model
from pathlib import Path
import sys
import time
import math

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
from src import build_call  # type: ignore


DURATIONS = []
@dataclass
class Generator:
    """Generate the appropriate answer."""

    model: Small_LLM_Model
    functions: str


    def tokenize_name(self, names: list[str]) -> dict[str, list[int]]:
        """Tokenize a name and return a dictionary mapping it to its tokens.

        Args:
            names: The list of functions name to process.

        Returns:
            A dictionary containing the original name and its list of tokens
            (e.g., {"fn_add_number": [8822, 2891, 5500]}).
        """
        tk_names = {}
        for name in names:
            tk_name = [int(t) for t in self.model.encode(name)[0]]
            tk_names[name] = tk_name

        return tk_names


    def masker_logits(self, logits: list[float], allowed_ids: set[int]) -> int:
        """Verify if the logits predicted is allowed."""
        best_id = None
        best_score = -math.inf

        if not allowed_ids:
            raise Exception("There is no referenced functions definitions.")

        for token_id in allowed_ids:
            score = logits[token_id]
            if score > best_score:
                best_score = score
                best_id = token_id

        return best_id

    def choose_fn_name(self, prompt_ids: list[int],
                       funcs_def: dict[str, list[int]]) -> str:
        """Choose a function name."""
        generated = []

        while True:
            candidates = [nms for nms, ids in funcs_def.items()
                          if ids[:len(generated)] == generated]
            if not candidates:
                raise ValueError("Cannot get the name properly.")
            valid = [nm for nm in candidates
                     if len(funcs_def[nm]) == len(generated)]
            others = [candidate for candidate in candidates
                      if candidate not in valid]
            if valid and not others:
                return valid[0]
            allowed = {funcs_def[nm][len(generated)] for nm in others}
            end = self.model.encode('"')
            if valid:
                allowed.add(end)

            if len(allowed) == 1:
                token = next(iter(allowed))
            else:
                logits = self.model.get_logits_from_input_ids(
                    prompt_ids + generated)
                token = self.masker_logits(logits, allowed)

            if token == end:
                return valid[0]

            generated.append(token)

    def pick_function(self, prompt_text: str) -> tuple[str, list[int]]:
        """Pick the function."""
        prompt = f"According to the user request {prompt_text}," \
                 "Get the function with its parameters."

        ids = self.model.encode(prompt)
        funcs_def = self.tokenize_name(self.functions)
        fn_name = self.choose_fn_name(ids, funcs_def)
        ids += funcs_def[fn_name]

        return (fn_name, ids)

    def generate(self, prompts: str, funcs_def: str) -> tuple[str, int, float]:
        """Generate the llm answer based on the prompt."""
        prompt_fn_name = f"""Here's a list functions the only you can use with
its description: {funcs_def}.
Get the name of the appropriate function corresponding to the following
requests {prompts}.
The fuction name corresponding is: \""""

        tokenized = self.model.encode(prompt_fn_name)
        ids = [int(tk) for tk in tokenized[0]]

        fn_name = ''
        while True:
            debut = time.perf_counter()

            logits = self.model.get_logits_from_input_ids(ids)
            best = max(range(len(logits)), key=lambda i: logits[i])
            ids.append(best)

            try:
                decode = self.model.decode([int(best)])
            except Exception:
                decode = "(null)"
            DURATIONS.append(time.perf_counter() - debut)

            fn_name += decode
            if '.' in decode:
                break

        total_time = sum(DURATIONS)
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
            name, minutes, seconds = Generator().generate(prompt.prompt, all_funcs_str)
            answers.append((name, minutes, seconds))
        # prompt = "What is the sum of 2 and 4?"
        # name, minutes, seconds = generate(prompt, all_funcs_str)

        print("\033c")
        for answer in answers:
            name, minutes, seconds = answer
            print(f"Answer: {name}")
            print(f"Total: {minutes}min {seconds}s")

    except KeyboardInterrupt:
        print("Do not interrupt please")
        sys.exit(1)
