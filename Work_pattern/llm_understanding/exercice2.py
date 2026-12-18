"""
Étape 2 : Le décodage contraint, sans modèle.

Analogie : un videur de boîte de nuit.
Le LLM propose des scores (logits) pour chaque token.
Le videur (le masque) laisse passer seulement les tokens autorisés.
Les autres reçoivent -inf → score impossible, jamais choisis.
"""

import math


# ===== Ex 2.1 : Le masque =====

FAKE_VOCAB = ["{", "}", "\"", "1", "2", "abc", " "]
FAKE_LOGITS = [0.5, 3.0, 1.2, 2.5, -1.0, 4.0, 0.1]


def masked_argmax(logits, allowed_ids):
    """Allowed ids."""
    best_id = None
    best_score = -math.inf

    for token_id in allowed_ids:
        score = logits[token_id]
        if score > best_score:
            best_score = score
            best_id = token_id

    return best_id


def mask_tester():
    print("=== Ex 2.1 : Le masque ===\n")

    # Sans masque : tous les ids sont autorisés
    all_ids = list(range(len(FAKE_VOCAB)))
    winner = masked_argmax(FAKE_LOGITS, all_ids)
    print(f"Sans masque → id {winner} = \"{FAKE_VOCAB[winner]}\"")
    print(f"  (attendu: id 5 = \"abc\")")

    # Avec masque : seuls les chiffres (ids 3 et 4) sont autorisés
    digit_ids = [3, 4]  # "1" et "2"
    winner = masked_argmax(FAKE_LOGITS, digit_ids)
    print(f"Chiffres seuls → id {winner} = \"{FAKE_VOCAB[winner]}\"")
    print(f"  (attendu: id 3 = \"1\")\n")


# ===== Ex 2.2 : Choisir un nom de fonction =====

FUNCTION_NAMES = [
    "fn_get",
    "fn_get_square",
    "fn_greet",
    "fn_root",
    "fn_square",
]

TOKENS = ["fn", "_get", "_square", "_root", "_greet", "\""]


def find_valid_tokens(text_so_far, tokens, function_names):
    """
    Un token est valide si :
    - texte + token est le début d'au moins un nom (préfixe), OU
    - texte est déjà un nom complet et le token est " (on ferme la chaîne)
    """
    valid = []

    for i, token in enumerate(tokens):
        candidate = text_so_far + token

        # Cas 1 : le candidat est un préfixe ou un nom complet
        is_valid = False
        for name in function_names:
            if name.startswith(candidate):
                is_valid = True
                break

        # Cas 2 : le texte est déjà un nom complet et le token ferme (")
        is_closing = (token == "\"" and text_so_far in function_names)

        if is_valid or is_closing:
            valid.append(i)

    return valid


def test_function_names():
    print("=== Ex 2.2 : Choisir un nom de fonction ===\n")

    # Après "fn_get" : _square est valide (fn_get_square), " est valide (fin)
    text = "fn_get"
    valid = find_valid_tokens(text, TOKENS, FUNCTION_NAMES)
    print(f"Après \"{text}\" → tokens valides :")
    for v in valid:
        print(f"  id {v} = \"{TOKENS[v]}\"")

    # Après "fn_greet" : seul " est valide (nom complet, on ferme)
    text = "fn_greet"
    valid = find_valid_tokens(text, TOKENS, FUNCTION_NAMES)
    print(f"Après \"{text}\" → tokens valides :")
    for v in valid:
        print(f"  id {v} = \"{TOKENS[v]}\"")

    # Piège : fn_get est le début de fn_get_square
    print()
    print("⚠️  Piège : \"fn_get\" est complet, mais aussi début de \"fn_get_square\".")
    print("   On ne sait pas quand finir sans info supplémentaire.\n")


# ===== Ex 2.3 : Un nombre JSON =====

def classify_json_number(text):
    """
    Dis si un texte est :
    - "invalide"       → ne peut jamais devenir un nombre JSON
    - "début valide"   → pourrait devenir un nombre si on ajoute des chars
    - "complet"        → c'est déjà un nombre JSON valide

    Règles JSON pour un nombre :
      nombre = ["-"] entier ["." chiffres] [("e"|"E") ["+"|"-"] chiffres]
      entier = "0" | (chiffre_non_nul chiffres)
    Pas de + au début, pas de 0 en tête (01 interdit), pas de . au début.
    """
    # Machine à états
    # Chaque état dit : "où suis-je dans la lecture du nombre ?"
    STATE_START = "start"
    STATE_MINUS = "minus"           # on a lu "-"
    STATE_ZERO = "zero"             # on a lu "0" (entier = 0)
    STATE_DIGITS = "digits"         # on lit les chiffres de l'entier
    STATE_DOT = "dot"               # on a lu le "."
    STATE_FRAC_DIGITS = "frac"      # chiffres après le point
    STATE_E = "exp_start"           # on a lu "e" ou "E"
    STATE_E_SIGN = "exp_sign"       # on a lu le signe de l'exposant
    STATE_E_DIGITS = "exp_digits"   # chiffres de l'exposant
    STATE_INVALID = "invalid"

    state = STATE_START

    for ch in text:
        if state == STATE_START:
            if ch == '-':
                state = STATE_MINUS
            elif ch == '0':
                state = STATE_ZERO
            elif ch.isdigit():
                state = STATE_DIGITS
            else:
                state = STATE_INVALID

        elif state == STATE_MINUS:
            if ch == '0':
                state = STATE_ZERO
            elif ch.isdigit():
                state = STATE_DIGITS
            else:
                state = STATE_INVALID

        elif state == STATE_ZERO:
            # Après "0", on ne peut PAS avoir un autre chiffre (01 interdit)
            if ch == '.':
                state = STATE_DOT
            elif ch in 'eE':
                state = STATE_E
            else:
                state = STATE_INVALID

        elif state == STATE_DIGITS:
            if ch.isdigit():
                state = STATE_DIGITS
            elif ch == '.':
                state = STATE_DOT
            elif ch in 'eE':
                state = STATE_E
            else:
                state = STATE_INVALID

        elif state == STATE_DOT:
            if ch.isdigit():
                state = STATE_FRAC_DIGITS
            else:
                state = STATE_INVALID

        elif state == STATE_FRAC_DIGITS:
            if ch.isdigit():
                state = STATE_FRAC_DIGITS
            elif ch in 'eE':
                state = STATE_E
            else:
                state = STATE_INVALID

        elif state == STATE_E:
            if ch in '+-':
                state = STATE_E_SIGN
            elif ch.isdigit():
                state = STATE_E_DIGITS
            else:
                state = STATE_INVALID

        elif state == STATE_E_SIGN:
            if ch.isdigit():
                state = STATE_E_DIGITS
            else:
                state = STATE_INVALID

        elif state == STATE_E_DIGITS:
            if ch.isdigit():
                state = STATE_E_DIGITS
            else:
                state = STATE_INVALID

        else:
            state = STATE_INVALID

        if state == STATE_INVALID:
            return "invalide"

    # On a lu tout le texte. L'état final dit si c'est complet ou juste un début.
    complete_states = {STATE_ZERO, STATE_DIGITS, STATE_FRAC_DIGITS, STATE_E_DIGITS}
    partial_states = {STATE_START, STATE_MINUS, STATE_DOT, STATE_E, STATE_E_SIGN}

    if state in complete_states:
        return "complet"
    elif state in partial_states:
        return "début valide"
    else:
        return "invalide"


def test_json_number():
    print("=== Ex 2.3 : Un nombre JSON ===\n")

    tests = [
        ("-",  "début valide"),
        ("12.", "début valide"),
        ("0",  "complet"),
        ("01", "invalide"),
        (".5", "invalide"),
        ("1e", "début valide"),
        ("+1", "invalide"),
    ]

    for text, expected in tests:
        result = classify_json_number(text)
        ok = "✅" if result == expected else "❌"
        print(f"  {ok} \"{text}\" → {result}  (attendu: {expected})")

    # Bonus : tester un token entier
    print()
    token = "345"
    result = classify_json_number(token)
    print(f"  Token entier \"{token}\" → {result}")
    print(f"  (un token multi-char est valide si chaque char passe la machine)\n")


# ===== Ex 2.4 : Une chaîne JSON =====

def classify_json_string(text):
    """
    Vérifie si un texte est une chaîne JSON valide, un début, ou invalide.

    Règles :
    - Commence par "
    - Dans les guillemets : tout sauf " et \\ non échappés, et contrôle (< 0x20)
    - Après \\ : seulement ", \\, /, b, f, n, r, t, ou u + 4 hex
    - Finit par " (non échappé)
    """
    STATE_EXPECT_QUOTE = "wait_quote"   # on attend le " d'ouverture
    STATE_NORMAL = "normal"             # dans la chaîne, chars normaux
    STATE_ESCAPE = "escape"             # on vient de lire un \
    STATE_UNICODE = "unicode"           # on lit \uXXXX
    STATE_DONE = "done"                 # on a lu le " de fermeture
    STATE_INVALID = "invalid"

    ESCAPE_CHARS = set('"\\\\/bfnrt')

    state = STATE_EXPECT_QUOTE
    unicode_count = 0

    for ch in text:
        if state == STATE_EXPECT_QUOTE:
            if ch == '"':
                state = STATE_NORMAL
            else:
                return "invalide"

        elif state == STATE_NORMAL:
            if ch == '"':
                state = STATE_DONE
            elif ch == '\\':
                state = STATE_ESCAPE
            elif ord(ch) < 0x20:
                return "invalide"
            # else: char normal, on reste

        elif state == STATE_ESCAPE:
            if ch in ESCAPE_CHARS:
                state = STATE_NORMAL
            elif ch == 'u':
                state = STATE_UNICODE
                unicode_count = 0
            else:
                return "invalide"

        elif state == STATE_UNICODE:
            if ch in '0123456789abcdefABCDEF':
                unicode_count += 1
                if unicode_count == 4:
                    state = STATE_NORMAL
            else:
                return "invalide"

        elif state == STATE_DONE:
            # Après le " de fermeture, plus rien n'est autorisé
            return "invalide"

    if state == STATE_DONE:
        return "complet"
    elif state == STATE_INVALID:
        return "invalide"
    else:
        return "début valide"


def test_json_string():
    print("=== Ex 2.4 : Une chaîne JSON ===\n")

    tests = [
        ('"hello"',        "complet"),
        ('"hello',         "début valide"),
        ('"he\\nllo"',      "complet"),       # \n échappé → valide
        ('"he\\xllo"',     "invalide"),      # \x pas autorisé
        ('"\\u0041"',      "complet"),       # A = "A"
        ('"\\u004',        "début valide"),  # \u incomplet (3 hex sur 4)
        ('hello',          "invalide"),      # pas de " au début
        ('"a\\',           "début valide"),  # \ en attente
        ('"tab\there"',    "invalide"),      # \t (vrai tab, char contrôle)
        ('"',              "début valide"),  # juste le " d'ouverture
    ]

    for text, expected in tests:
        result = classify_json_string(text)
        ok = "✅" if result == expected else "❌"
        display = text.replace('\t', '\\t')
        print(f"  {ok} {display:20s} → {result:15s} (attendu: {expected})")
    print()


# ===== Main =====

if __name__ == "__main__":
    print("=" * 50)
    print("  Étape 2 : Décodage contraint (sans modèle)")
    print("=" * 50)
    print()

    mask_tester()
    test_function_names()
    test_json_number()
    test_json_string()

    print("Résumé :")
    print("  - Le masque filtre les tokens avant le choix (argmax).")
    print("  - Pour les noms : on vérifie que le texte reste un préfixe valide.")
    print("  - Pour JSON : une machine à états dit quels chars sont permis.")
    print("  - Le videur (masque) + le LLM (logits) = décodage contraint.")
