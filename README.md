*This project has been created as part of the 42 curriculum by **haranivo***

---

# Table of contents
1. [Description](#description)
2. [Algorithm explanation](#algorithm-explanation)
    - [Design decisions](#design-decisions)
    - [Performance analysis](#performance-analysis)
3. [Challenges faced](#challenges-faced)
4. [Testing strategy](#testing-strategy)
5. [Instructions](#instructions)
    - [Example usage](#example-usage)
6. [Resources](#resources)
    - [Use of AI](#use-of-ai)

# Description

**Call me maybe** is an introduction to function calling in LLMs. The program
reads requests written in natural language and turns each one into a function
call: the name of the function to use, and its arguments with the right types.
It does not answer the request or execute the function.

For example, `What is the sum of 2 and 3?` does not give `5`, but:

```json
{
  "prompt": "What is the sum of 2 and 3?",
  "name": "fn_add_numbers",
  "parameters": {"a": 2.0, "b": 3.0}
}
```

The model is **Qwen/Qwen3-0.6B**, used through the provided `llm_sdk` package.
A model this small often writes broken JSON when it is only asked to in a
prompt. This project uses **constrained decoding** instead: at each step, the
model can only choose among the tokens that keep the output valid.

| File | Role |
|---|---|
| `src/__main__.py` | Runs the program, displays and writes the results |
| `src/loader.py` | Reads the command-line arguments and loads the inputs |
| `src/parser.py` | Reads and validates the JSON files, defines `ParseError` |
| `src/model.py` | Pydantic models: `Prompt`, `Function_def`, `Arguments` |
| `src/generator.py` | Constrained decoding |
| `src/constant.py` | Banners |

# Algorithm explanation

An LLM writes one token at a time. For the token IDs it receives, it returns
one score (logit) for every token of its vocabulary. Constrained decoding acts
between the scores and the choice:

1. Encode the text written so far into token IDs.
2. Work out which tokens are allowed at this step.
3. Ask the model for the logits.
4. Keep the **allowed** token with the highest logit.
5. Add it to the text and start again until the value is complete.

Ignoring the forbidden tokens gives the same result as setting their logits to
negative infinity and then taking the best one.

The program writes the fixed parts of the JSON itself (braces, keys, commas).
The model only generates what requires a decision: the function name and the
value of each argument.

### 1. Choosing the function (`choose_fn_name`)

The prompt contains a menu of all the functions (name, parameters,
description), then the user request, and ends with `{"name": "`. The model has
to continue with a name.

Every function name is tokenized once at startup. At each step:

- only the names that start with the tokens already generated are kept;
- the allowed tokens are the next token of each remaining name;
- if one name is complete but is also the beginning of a longer one, the
  closing quote is allowed too, so that the model decides whether to stop;
- when a single complete name is left, it is returned.

The model therefore makes the choice, but it cannot invent a function.

### 2. Generating the arguments (`fill_parameters`)

The arguments are generated in the order of the definition. Each value is added
to the text before the next one is generated, so the model sees what it has
already filled in.

| Type | Allowed tokens | End of the value |
|---|---|---|
| `number` | Digits, `-` and `.` if the result can still become a JSON number | `,` or `}`, once the number is complete |
| `integer` | Same, without `.` | `,` or `}`, once the number is complete |
| `boolean` | The tokens of `true` and `false` | When one of the two is complete |
| `string` | Any token that is valid inside a JSON string | First quote that is not escaped |

**Numbers** use two regular expressions. The *prefix* one tells whether the
text can still become a number, the *complete* one tells whether it already is:

| Text so far | Valid prefix | Complete | Can the model stop? |
|---|---|---|---|
| `-` | yes | no | no |
| `12` | yes | yes | yes |
| `12.` | yes | no | no |
| `12.5` | yes | yes | yes |
| `01` | no | no | never generated |

**Strings** can contain almost anything, so the allowed tokens cannot be listed
in advance. The tokens are sorted from the highest logit to the lowest, and the
first valid one is taken. `string_step` checks a token character by character:

- a control character or an incomplete character makes the token invalid;
- after a `\`, only `\`, `n`, `r`, `t` and `"` are accepted;
- a quote that is not escaped closes the string. If the token holds other
  characters after this quote, such as `",`, they are dropped.

## Design decisions

- **The model does not write the JSON structure.** Fixed parts are known in
  advance. Writing them in the code avoids useless calls to the model and
  guarantees the keys.
- **No model call when there is no choice.** If only one token is allowed,
  `best_token` returns it directly. This is common in function names, which
  often start the same way (`fn_`).
- **Greedy choice.** The best allowed token is always taken, with no random
  sampling, because the goal is a precise answer and not a creative one.
- **One function for names and booleans.** Choosing between `true` and `false`
  is the same problem as choosing a name in a list, so `choose_fn_name` is
  reused.
- **Limits on length.** A number stops after 30 tokens and a string after 100,
  so generation always ends.
- **Pydantic validation of the inputs.** Models are strict and refuse unknown
  keys, so a wrong file is reported before the model is loaded.
- **A failed prompt does not stop the program.** It is reported on the error
  output and skipped, and the other results are still written.

Known limits:

- the supported types are `string`, `number`, `integer` and `boolean`. Arrays
  and nested objects are refused when the file is loaded;
- a character that the tokenizer splits into several tokens, like some emojis,
  cannot be generated in a string.

## Performance analysis

- **Speed:** about **1 min 30 s** on average for the 11 provided prompts, on the
  Ubuntu computers of the school. The limit given by the subject is 5 minutes.
  Most of the work is in the calls to the model: the SDK takes the whole text
  at each call, so each generated token requires a full pass. Long strings are
  the slowest values, because each of their tokens needs a call.
- **Reliability:** the output file is always valid JSON. The structure is
  written by the program, the values are constrained to their type, and the
  file is produced by `json.dump`. The names always come from the definition
  file.
- **Accuracy:** constrained decoding guarantees the *form* of the answer, not
  its *meaning*. Choosing the right function and the right values still depends
  on the model. Requests that need a regular expression are the hardest,
  because the model has to create the pattern instead of copying a value from
  the request.

# Challenges faced

- **Knowing where to start.** The subject brings many new notions at once:
  tokens, logits, constrained decoding. I first learned how a model generates
  text, then divided the project into steps: read the inputs, choose the
  function, fill in the arguments, write the output.
- **Finding the algorithm.** The solution was to use the same idea everywhere:
  list what is allowed, then let the model choose the best option. Only the way
  of computing the allowed tokens changes from one type to another.
- **Constrained decoding of strings (`gen_string`).** This was the hardest
  part. Unlike a name or a number, a string has no short list of valid tokens.
  A token can also hold several characters, including the closing quote
  followed by something else, and a backslash changes the meaning of the next
  character, even when it is in the next token. I solved it by testing the
  tokens from the best to the worst, reading each one character by character,
  and remembering between two tokens whether the last character was a
  backslash.

# Testing strategy

The project was validated manually:

- running the program on the provided files in `data/input/`;
- reading the generated JSON file and comparing each function name and each
  argument with the request;
- checking that the types match `functions_definition.json`.

The code style and the types are checked with `make lint` (`flake8` and
`mypy`).

# Instructions

**Requirements:** Python 3.14 or later, [uv](https://docs.astral.sh/uv/), and an
internet connection for the first run, which downloads the model.

```bash
make install    # install the dependencies (uv sync)
make run        # run with the default files
```

| Command | Effect |
|---|---|
| `make install` | Install the dependencies |
| `make run` | Run the program with the default files |
| `make lint` | Run `flake8` and `mypy` |
| `make lint-strict` | Same, with `mypy --strict` |
| `make clean` | Remove the caches, **including the model downloaded by `make run`** |
| `make fclean` | `make clean`, and remove the virtual environment |

To use the Python debugger:

```bash
uv run python -m pdb -m src
```

## Example usage

With the default files:

```bash
uv run python -m src
```

With other files:

```bash
uv run python -m src \
    --functions_definition data/input/functions_definition.json \
    --input data/input/function_calling_tests.json \
    --output data/output/function_calls.json
```

| Option | Default value |
|---|---|
| `--functions_definition` | `data/input/functions_definition.json` |
| `--input` | `data/input/function_calling_tests.json` |
| `--output` | `data/output/function_calling_results.json` |

The input file is a list of requests:

```json
[
  {"prompt": "What is the sum of 2 and 3?"},
  {"prompt": "Reverse the string 'hello'"}
]
```

The definition file describes the available functions:

```json
[
  {
    "name": "fn_reverse_string",
    "description": "Reverse a string and return the reversed result.",
    "parameters": {"s": {"type": "string"}},
    "returns": {"type": "string"}
  }
]
```

The output file has this format:

```json
[
  {
    "prompt": "What is the sum of 2 and 3?",
    "name": "fn_add_numbers",
    "parameters": {
      "a": 2.0,
      "b": 3.0
    }
  },
  {
    "prompt": "Reverse the string 'hello'",
    "name": "fn_reverse_string",
    "parameters": {
      "s": "hello"
    }
  }
]
```

If an input file is missing, unreadable, empty or badly formatted, the program
displays an error message and exits with status 1.

# Resources

- [Efficient Guided Generation for Large Language Models](https://arxiv.org/abs/2307.09702)
  (Willard and Louf): guiding generation with regular expressions
- [Byte-Pair Encoding tokenization](https://huggingface.co/learn/llm-course/chapter6/5)
  (Hugging Face course): how a tokenizer splits text
- [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B): model card
- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259): the JSON format, used for
  the rules on numbers and strings
- [Pydantic documentation](https://docs.pydantic.dev/): validation of the inputs
- [uv documentation](https://docs.astral.sh/uv/): management of the dependencies

## Use of AI

AI was used as a mentor and a reviewer, for these tasks:

- **Understanding the concepts:** tokenizer, logits and constrained decoding.
- **Planning:** dividing the project into steps and organising the files.
- **Review and debugging:** finding errors in the code.
- **Wording:** improving the messages shown to the user and the docstrings.
- **README:** help with writing this document, based on the code and on my
  answers about my results, my difficulties and my tests.
