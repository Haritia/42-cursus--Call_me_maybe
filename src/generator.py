#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   generator.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/15 17:15:17 by haranivo            #+#    #+#            #
#   Updated: 2026/12/22 16:11:46 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Generate the llm answer depending the prompt."""


from pydantic.dataclasses import dataclass
from pydantic import ConfigDict
from llm_sdk import Small_LLM_Model
from .model import Function_def
from typing import Any


@dataclass(config=ConfigDict(arbitrary_types_allowed=True)) # arbitrary_types_allowed=True allows the use of non-pydantic types in the dataclass
class Generator:
    """Generate the appropriate answer."""

    model: Small_LLM_Model
    functions: list[Function_def]

    def __post_init__(self) -> None:
        """Initialize the Generator needs."""
        self.funcs_path = self.tokenize_name([f.name for f in self.functions])
        self.end_ids = {self.to_ids('"')[0], self.to_ids('",')[0]}

        lines: list[str] = []
        for f in self.functions:
            params = ", ".join(f"{name}: {arg.type}"
                               for name, arg in f.parameters.items())
            lines.append(f"- {f.name}({params}): {f.description or ''}")

        self.menu = (
            "You are a function picker. You have a list of the "
            + "available functions with their description here:\n"
            + "\n".join(lines)
            + "\n\n"
        )

        self.num_ids = {self.to_ids(c)[0]: c for c in "0123456789.-"}
        self.num_end = {self.to_ids(c)[0] for c in (",", "}", "}}")}
        self.bool_path = self.tokenize_name(["true", "false"])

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
            tk_name = self.to_ids(name)
            tk_names[name] = tk_name

        return tk_names

    def masker_logits(self, logits: list[float], allowed_ids: set[int]) -> int:
        """Verify if the logits predicted is allowed."""
        # best_id = None
        # best_score = -math.inf

        if not allowed_ids:
            raise ValueError("No token allowed at this step.")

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
        generated: list[int] = []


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
                allowed |= self.end_ids

            if len(allowed) == 1:
                token = next(iter(allowed))
            else:
                logits = self.model.get_logits_from_input_ids(
                    prompt_ids + generated)
                token = self.masker_logits(logits, allowed)

            if token in self.end_ids:
                return valid[0]

            generated.append(token)

    def to_ids(self, text: str) -> list[int]:
        """Convert a text to ids."""
        return [int(t) for t in self.model.encode(text)[0]]

    def pick_function(self, prompt_text: str) -> tuple['Function_def', str]:
        """Pick the function."""
        prompt_finder = (
            self.menu
            + f"According to the user request :{prompt_text},"
            + "you have to pick the most appropriate function that matches" 
            + ' the user request. Answer in JSON: {"name": "'
        )

        ids = self.to_ids(prompt_finder)
        fn_name = self.choose_fn_name(ids, self.funcs_path)
        fn = next(f for f in self.functions if f.name == fn_name)

        return (fn, prompt_finder + fn_name)
    
    def gen_number(self, nbr: str) -> float:
        """Generate the number for the parameters."""
        COMPLETE = re.compile(r"-?(0|[1-9]\d*)(\.\d+)?")
        PREFIX = re.compile(r"^[+-]?((0|[1-9]\d*)(\.\d*)?)?$")
        ids = self.to_ids(nbr)
        out = ""
        for _ in range(30):
            # allowed = les ids de num_ids dont le caractère c donne un DÉBUT valide quand on fait out + c
            allowed = {id for id, c in self.num_ids.items()
                       if PREFIX.fullmatch(out + c)}
            if COMPLETE.fullmatch(out):
                allowed |= self.num_end
            if len(allowed) == 1:
                token = next(iter(allowed))
            else:
                logits = self.model.get_logits_from_input_ids(ids)
                token = self.masker_logits(logits, allowed)
            if token in self.num_end:
                break
            out += self.num_ids[token]
            ids.append(token)

        return float(out)

    """Le boolean (étape 5)

L'idée : choisir entre true et false, c'est le même problème que choisir un nom de fonction dans une liste. Tu as déjà la méthode : choose_fn_name.

À faire :

Dans __post_init__, crée self.bool_path avec tokenize_name, à partir de la liste ["true", "false"].
Dans fill_parameters, pour le type boolean :
mot = choose_fn_name(to_ids(text), self.bool_path)
valeur = (mot == "true")
"""

    # def fill_parameters(self, fn: 'Function_def', text: str) -> dict[str, Any]:
    #     """Fill the parameters."""
    #     def is_valid_number(nbr: str) -> bool:
    #         """Validate the float number."""
    #         try:
    #             float(nbr)
    #             return True
    #         except ValueError:
    #             return False

    #     def gen_number(value: str) -> str:
    #         """Geerate a number for the parameters."""
    #         out = ""
    #         for _ in range(30):
    #             out = [c for c in value if is_valid_number(out + c)]
    #             if isinstance(out, float):
    #                 out += "}"
    #         return out

        # text += '", "parameters": {'

        # for param, arg in fn.parameters.items():
        #     if text[-1] != '{':
        #         text += ', '
        #     text += f'"{param}": '
        #     match arg.type:
        #         case "number":
        #             text += f'{arg.value}'
        #         case "string":
        #             text += f'"{arg.value}"'
        #         case "boolean":
        #             text += f'{str(arg.value).lower()}'
        # text += '}'

#     def generate(self, prompts: str, funcs_def: str) -> str:
#         """Generate the llm answer based on the prompt."""
#         prompt_fn_name = f"""Here's a list functions the only you can use with
# its description: {funcs_def}.
# Get the name of the appropriate function corresponding to the following
# requests {prompts}.
# The fuction name corresponding is: \""""

#         tokenized = self.model.encode(prompt_fn_name)
#         ids = [int(tk) for tk in tokenized[0]]

#         fn_name = ''
#         while True:
#             logits = self.model.get_logits_from_input_ids(ids)
#             best = max(range(len(logits)), key=lambda i: logits[i])
#             ids.append(best)
#             try:
#                 decode = self.model.decode([int(best)])
#             except Exception:
#                 decode = "(null)"

#             fn_name += decode
#             if decode.strip() in ('.', '"', '!'):
#                 break

#         fn_name = fn_name.strip().rstrip('."!')
#         return fn_name
