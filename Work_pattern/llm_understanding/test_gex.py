#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   test_gex.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/22 15:07:24 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 10:36:51 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import re

COMPLETE = re.compile(r"-?(0|[1-9]\d*)(\.\d+)?")
PREFIX = re.compile(r"-?((0|[1-9]\d*)(\.\d*)?)?$")
COM_INT = re.compile(r"-?(0|[1-9]\d*)")
PRE_INT = re.compile(r"-?(0|[1-9]\d*)?")

# COM_INT = re.compile(r"(?!-0$)-?(0|[1-9]\d*)")
# PRE_INT   = re.compile(r"(?!-0$)-?(0|[1-9]\d*)?$")

# # --- 2. POUR LES DÉCIMAUX (FLOAT) : point obligatoire ---
# COMPLETE = re.compile(r"(?!-0\.0+$)-?(0|[1-9]\d*)\.\d+")
# PREFIX = re.compile(r"(?!-0$)-?((0|[1-9]\d*)(\.\d*)?)?$")

cas = [("", True, False), ("-", True, False), ("0", True, True),
       ("12", True, True), ("12.", False, False), ("12.5", False, False),
       ("012", False, False), ("1.2.", False, False), ("--", False, False)]

for texte, debut, complet in cas:
    d = PRE_INT.fullmatch(texte) is not None
    c = COM_INT.fullmatch(texte) is not None
    ok = "OK" if (d, c) == (debut, complet) else "FAUX"
    print(f"{ok:4} {texte!r:8} début={d} complet={c}")
n = COMPLETE.fullmatch('5') is not None
print(f"{n}")


print("=" * 42)

pattern = re.compile(r'^"(?:[^"\\]|\\["\\ntvb])*"$')
print("\\")
print(bool(pattern.fullmatch(r'"hello\nworld"')))   # True
print(bool(pattern.fullmatch(r'"say \"hi\""')))     # True
print(bool(pattern.fullmatch(r'"path\file"')))     # True
print(bool(pattern.fullmatch(r'"unclosed\"')))      # False (\" is escaped, no closing ")
print(bool(pattern.fullmatch(r'"bad\escape"')))     # False (\e is not allowed)
print(bool(pattern.fullmatch(r'"extra"quote"')))    # False (unescaped " in the middle)
