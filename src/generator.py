#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   generator.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/15 17:15:17 by haranivo            #+#    #+#            #
#   Updated: 2026/12/21 16:20:10 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Generate the llm answer depending the prompt."""

from dataclasses import dataclass
from llm_sdk import Small_LLM_Model
from .model import Function_def
from typing import Any


@dataclass
class Generator:
    """Generate the appropriate answer."""

    model: Small_LLM_Model
    functions: list[Function_def]

    def __post_init__(self) -> None:
        """Initialize the Generator needs."""
        self.funcs_path = self.tokenize_name([f.name for f in self.functions])
        self.quote_id = self.to_ids('"')[0]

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
        # best_score = -math.inf

        if not allowed_ids:
            raise Exception("There is no referenced functions definitions.")

        # for token_id in allowed_ids:
        #     score = logits[token_id]
        #     if score > best_score:
        #         best_score = score
        #         best_id = token_id
        best_id = max(allowed_ids, key=lambda i: logits[i])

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

            if valid:
                allowed.add(self.quote_id)

            if len(allowed) == 1:
                token = next(iter(allowed))
            else:
                logits = self.model.get_logits_from_input_ids(
                    prompt_ids + generated)
                token = self.masker_logits(logits, allowed)

            if token == self.quote_id:
                return valid[0]

            generated.append(token)

    def to_ids(self, text: str) -> list[int]:
        """Convert a text to ids."""
        return [int(t) for t in self.model.encode(text)[0]]

    def pick_function(self, prompt_text: str) -> tuple[str, list[int]]:
        """Pick the function."""
        prompt = f"According to the user request {prompt_text}," \
                 "Get the function with its parameters."

        ids = self.to_ids(prompt)
        fn_name = self.choose_fn_name(ids, self.funcs_path)
        ids += self.funcs_path[fn_name]

        return (fn_name, ids)

    def fill_parameters(self, fn: 'Function_def', text: str) -> dict[str, Any]:
        """Fill the parameters."""
        def is_valid_number(nbr: str) -> bool:
            """Validate the float number."""
            try:
                float(nbr)
                return True
            except ValueError:
                return False

        def gen_number(value: str) -> str:
            """Geerate a number for the parameters."""
            out = ""
            for _ in range(30):
                out = [c for c in value if is_valid_number(out + c)]
                if isinstance(out, float):
                    out += "}"
            return out
            """METHODE gen_number(texte) -> float
  1. out = ""
  2. boucle (30 tours maximum) :
       a. autorisés = chaque caractère c si (out + c) est un DÉBUT valide
       b. si out est COMPLET : autoriser aussi ',' '}' et '}}'
       c. choisir le meilleur avec masker_logits
       d. si c'est un jeton de fin : stop ; sinon out += c
  3. renvoyer float(out)
            """
        text += '", "parameters": {'
        """pour chaque (nom, arg) de fn.parameters :
       a. si ce n'est pas le premier : texte += ', '
       b. texte += '"nom": '
       c. selon arg.type :
            number  → gen_number(texte)
            string  → gen_string(texte + '"')   # piège : le guillemet ouvrant
            boolean → choose_fn_name avec "true" et "false"
       d. ranger la valeur, puis texte += json.dumps(valeur)"""
        for param, arg in fn.parameters.items():
            if text[-1] != '{':
                text += ', '
            text += f'"{param}": '
            match arg.type:
                case "number":
                    text += f'{arg.value}'
                case "string":
                    text += f'"{arg.value}"'
                case "boolean":
                    text += f'{str(arg.value).lower()}'
        text += '}'

    def generate(self, prompts: str, funcs_def: str) -> str:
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
            logits = self.model.get_logits_from_input_ids(ids)
            best = max(range(len(logits)), key=lambda i: logits[i])
            ids.append(best)
            try:
                decode = self.model.decode([int(best)])
            except Exception:
                decode = "(null)"

            fn_name += decode.strip()
            if decode.strip() in ('.', '"', '!'):
                break

        fn_name = fn_name.strip().rstrip('."!')
        return fn_name
