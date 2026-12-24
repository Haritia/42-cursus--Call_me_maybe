#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   generator.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/15 17:15:17 by haranivo            #+#    #+#            #
#   Updated: 2026/12/24 06:41:44 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Generate the llm answer depending the prompt."""

try:
    from pydantic.dataclasses import dataclass
    from pydantic import ConfigDict
    from llm_sdk import Small_LLM_Model  # type: ignore
    from .model import Function_def
    from typing import Any
    import re
    import json
except KeyboardInterrupt:
    print("☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆")
    exit(1)
except Exception as e:
    print(f"[generator.py] Import failed: {type(e).__name__}: {e}\n"
          "Run 'uv sync', then try again.")
    exit(1)


COMPLETE_FLOAT = re.compile(r"-?(0|[1-9]\d*)(\.\d+)?")
PREFIX_FLOAT = re.compile(r"-?((0|[1-9]\d*)(\.\d*)?)?")
COMPLETE_INT = re.compile(r"-?(0|[1-9]\d*)")
PREFIX_INT = re.compile(r"-?(0|[1-9]\d*)?")


@dataclass(config=ConfigDict(arbitrary_types_allowed=True))
class Generator:
    """Generate the appropriate answer."""

    model: Small_LLM_Model
    functions: list[Function_def]

    def __post_init__(self) -> None:
        """Precompute the menu and the allowed token IDs."""
        self.funcs_path = self.tokenize_name([f.name for f in self.functions])
        self.quote = self.to_ids('"')
        if len(self.quote) != 1:
            raise ValueError("Unsupported model: '\"' must be one token.")
        self.end_ids = {self.quote[0], self.to_ids('",')[0]}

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
            (e.g: {"fn_add_number": [8822, 2891, 5500]}).
        """
        tk_names = {}
        for name in names:
            tk_name = self.to_ids(name)
            tk_names[name] = tk_name

        return tk_names

    def masker_logits(self, logits: list[float], allowed_ids: set[int]) -> int:
        """Pick the allowed token with the highest logit.

        Args:
            logits: One score per token of the vocabulary.
            allowed_ids: The token IDs permitted at this step.

        Returns:
            The best allowed token ID.
        """
        if not allowed_ids:
            raise ValueError("No valid token left at this step.")

        best_id = max(allowed_ids, key=lambda i: logits[i])

        return best_id

    def best_token(self, ids: list[int], allowed: set[int]) -> int:
        """Choose the next token among the allowed ones.

        The model is not called when only one token is possible.

        Args:
            ids: The token IDs of the text so far.
            allowed: The token IDs permitted at this step.

        Returns:
            The chosen token ID.
        """
        if len(allowed) == 1:
            return next(iter(allowed))
        else:
            logits = self.model.get_logits_from_input_ids(ids)
            return self.masker_logits(logits, allowed)

    def choose_fn_name(self, prompt_ids: list[int],
                       funcs_def: dict[str, list[int]]) -> str:
        """Generate one name, token by token.

        Also used to choose between "true" and "false".

        Args:
            prompt_ids: The token IDs of the prompt.
            funcs_def: Each possible name with its token IDs.

        Returns:
            The chosen name.
        """
        generated: list[int] = []

        while True:
            candidates = [nms for nms, ids in funcs_def.items()
                          if ids[:len(generated)] == generated]
            if not candidates:
                raise ValueError("Generated tokens match no known name.")
            valid = [nm for nm in candidates
                     if len(funcs_def[nm]) == len(generated)]
            others = [candidate for candidate in candidates
                      if candidate not in valid]
            if valid and not others:
                return valid[0]
            tmp = {funcs_def[nm][len(generated)] for nm in others}
            allowed = set(tmp)
            if valid:
                allowed |= self.end_ids

            token = self.best_token(prompt_ids + generated, allowed)

            if (valid and token in self.end_ids
                    and token not in tmp):
                return valid[0]

            generated.append(token)

    def to_ids(self, text: str) -> list[int]:
        """Encode a text into token IDs."""
        return [int(t) for t in self.model.encode(text)[0]]

    def pick_function(self, prompt_text: str) -> tuple['Function_def', str]:
        """Ask the model which function answers the request.

        Args:
            prompt_text: The user request.

        Returns:
            The chosen function, and the prompt followed by its name.
        """
        prompt_text = json.dumps(prompt_text, ensure_ascii=False)
        prompt_finder = (
            self.menu
            + f"According to the user request: {prompt_text}, "
            + "you have to pick the most appropriate function that matches"
            + ' the user request. Answer in JSON: {"name": "'
        )

        ids = self.to_ids(prompt_finder)
        fn_name = self.choose_fn_name(ids, self.funcs_path)
        fn = next(f for f in self.functions if f.name == fn_name)

        return (fn, prompt_finder + fn_name)

    def gen_number(self, text: str, integer: bool = False) -> float | int:
        """Generate a number with constrained decoding.

        Args:
            text: The JSON written so far, ending before the value.
            integer: True to forbid the decimal point.

        Returns:
            An int if integer is True, otherwise a float. An empty
            result or a lone "-" gives 0.
        """
        ids = self.to_ids(text)
        out = ""
        if integer:
            prefix = PREFIX_INT
            complete = COMPLETE_INT
        else:
            prefix = PREFIX_FLOAT
            complete = COMPLETE_FLOAT
        for _ in range(30):
            allowed = {tk_id for tk_id, c in self.num_ids.items()
                       if prefix.fullmatch(out + c)}
            if complete.fullmatch(out):
                allowed |= self.num_end
            token = self.best_token(ids, allowed)
            if token in self.num_end:
                break
            out += self.num_ids[token]
            ids.append(token)

        if out in ('-', ''):
            out = '0'
        if integer:
            return int(out)
        return float(out)

    @staticmethod
    def string_step(chars: str, escaped: bool = False
                    ) -> tuple[str, bool, bool] | None:
        """Check one decoded token of a JSON string.

        Args:
            chars: The text of the candidate token.
            escaped: True if the previous character was a backslash.

        Returns:
            (kept_text, escaped, is_closed), or None if the token is
            not allowed inside a JSON string.
        """
        if not chars:
            return None
        string = ''
        for c in chars:
            if escaped:
                if c not in '\\nrt"':
                    return None
                escaped = False
            elif c == '"':
                return (string, escaped, True)
            elif c == '\\':
                escaped = True
            elif ord(c) < 32 or c == "\ufffd":
                return None
            string += c

        return (string, escaped, False)

    def gen_string(self, text: str) -> str:
        """Generate a string value until its closing quote.

        The value is cut after 100 tokens.

        Args:
            text: The JSON written so far, ending with the opening quote.

        Returns:
            The unescaped string.

        Raises:
            ValueError: If no token is valid inside the string.
        """
        ids = self.to_ids(text)
        raw = ""
        escaped = False
        for _ in range(100):
            logits = self.model.get_logits_from_input_ids(ids)
            bests = sorted(range(len(logits)), key=lambda i: logits[i],
                           reverse=True)
            for tk in bests:
                try:
                    peace = self.model.decode(int(tk))
                except Exception:
                    peace = ""
                string = self.string_step(peace, escaped)
                if string is not None:
                    break
            else:
                raise ValueError("No valid token to continue the string.")
            kept, escaped, complete = string
            raw += kept
            if complete:
                break
            ids.append(int(tk))
        if escaped:
            raw = raw[:-1]
        return str(json.loads('"' + raw + '"'))

    def fill_parameters(self, fn: 'Function_def', text: str) -> Any:
        """Generate every argument of the chosen function.

        Args:
            fn: The chosen function definition.
            text: The prompt followed by the function name.

        Returns:
            A dictionary of parameter names and typed values.
        """
        text += '", "parameters": {'
        values: Any = {}

        for param, arg in fn.parameters.items():
            if text[-1] != '{':
                text += ', '
            text += f'"{param}":'
            match arg.type:
                case "number":
                    number = self.gen_number(text)
                    values[param] = number
                    text += json.dumps(number)
                case "integer":
                    integer = self.gen_number(text, integer=True)
                    values[param] = integer
                    text += json.dumps(integer)
                case "string":
                    value = self.gen_string(text + '"')
                    values[param] = value
                    text += json.dumps(value)
                case "boolean":
                    val = self.choose_fn_name(self.to_ids(text),
                                              self.bool_path)
                    boolean = (val == "true")
                    values[param] = boolean
                    text += json.dumps(boolean)

        return values
