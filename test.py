# from rich import print
# from rich.panel import Panel
# from rich.console import Console
# from rich import box

# print(Panel(
#     "Hello, World!",
#     box=box.ROUNDED,
#     title="My Panel",
#     title_align="left",
#     subtitle="footer text",
#     subtitle_align="right",
#     expand=False,
#     style="on purple",
#     border_style="bold red",
#     width=30,
#     height=5,
#     padding=(0, 0),
#     highlight=True,
# ))

# dico = {
#     'hello': 'world',
#     'fuck': 'you',
#     'beach': 'bitch'
# }
# console = Console()
# console.print(dico["beach"])

# import json

# data = {"name": "Alice", "active": True}

# # Write Python object directly to a file
# try:
#     with open("data/outout/tia.txt", "w") as f:
#         json.dump(data, f, indent=8)
#     with open("data/outout/tia.txt", "r") as f:
#         loaded_data = json.load(f)
#     print(loaded_data["name"])
# except Exception as e:
#     print(f"Error: {e}")
# # Read JSON file directly into a Python dictionary

# print("==============================================================================")


# from typing import TypedDict
# from pydantic import TypeAdapter, ValidationError

# class User(TypedDict):
#     name: str
#     id: int

# # Create and reuse the adapter
# user_list_adapter = TypeAdapter(list[User])
# users = user_list_adapter.validate_python([{"name": "Fred", "id": "3"}, {"name": "Fred", "id": "3"}, {"name": "Fred", "id": "3"}])  # Coerces '3' -> 3
# users_json = user_list_adapter.validate_json('[{"name": "Alice", "id": 42}, {"name": "Alice", "id": 42}, {"name": "Alice", "id": 42}]')
# json_bytes = user_list_adapter.dump_json(users)

# print(user_list_adapter)
# print(users, type(users))
# print(users_json, type(users_json))
# print(json_bytes, type(json_bytes))
# print("=======================================================================")

# from pathlib import Path

# file_path = Path("Tester/test.txt")
# file_path.parent.mkdir(parents=True, exist_ok=True)

# with file_path.open("w", encoding="utf-8") as f:
#     f.write("New log entry\n")


# # =========================================================================

# def verifier_syntaxe_json(chemin_fichier: str) -> bool:
#   try:
#     with open(chemin_fichier, "r", encoding="utf-8") as fichier:
#       json.load(fichier)
#     return True
#   except json.JSONDecodeError as err:
#     print(
#         f"JSON invalide (ligne {err.lineno}, colonne {err.colno}) : {err.msg}"
#     )
#     return False

# verifier_syntaxe_json("data/output/function_calls.json")

print("===============================================================")

import textwrap

def get_message():
    # Use a backslash (\) after the opening quotes to avoid a leading blank line
    msg = """\Here's a list functions the only you can use with its
        description: {funcs_def}.
        Get the name of the appropriate function corresponding to the following
        requests {prompts}.
        The fuction name corresponding is: """
    return textwrap.dedent(msg)

print(get_message())

print("="*42)
def est_nombre_valide(chaine: str) -> bool:
    try:
        float(chaine)
        return True
    except ValueError:
        return False

# Tests
print(est_nombre_valide("-"))   # True
print(est_nombre_valide("-42."))    # True (considéré comme -42.0)
print(est_nombre_valide("-42.4.2")) # False

print("="*42)

import re


def est_nombre_valide(texte: str) -> bool:
    # Autorise un signe - ou + optionnel, des chiffres, et un seul point décimal optionnel
    pattern = r"^[+-]?(\d+(\.\d*)?|\.\d+)$"
    return bool(re.match(pattern, texte))


print(est_nombre_valide("-"))  # True
print(est_nombre_valide("-42."))  # True
print(est_nombre_valide("-42.4.2"))  # False

print("="*42)

import re


def est_saisie_nombre_valide(texte: str) -> bool:
    if not texte:
        return False
    # Autorise un seul + ou - au tout début, suivi optionnellement d'un nombre valide (même incomplet comme "-42." ou ".5")
    pattern = r"^[+-]?(\d+(\.\d*)?)?$"
    return bool(re.match(pattern, texte))


# Cas valides (y compris en cours de saisie)
print(est_saisie_nombre_valide("-"))  # True
print(est_saisie_nombre_valide("+"))  # True
print(est_saisie_nombre_valide("-42."))  # True
print(est_saisie_nombre_valide("-42.5"))  # True
print(est_saisie_nombre_valide("0.5"))  # True

# Cas invalides
print(est_saisie_nombre_valide("--"))  # False
print(est_saisie_nombre_valide("12+4"))  # False
print(est_saisie_nombre_valide("-42.4.2"))  # False
print(est_saisie_nombre_valide("-.9"))  # False

