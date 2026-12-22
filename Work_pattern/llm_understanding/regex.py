#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   regex.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/22 15:07:24 by haranivo            #+#    #+#            #
#   Updated: 2026/12/22 15:11:54 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import re

COMPLETE = re.compile(r"-?(0|[1-9]\d*)(\.\d+)?")
PREFIX = re.compile(r"^[+-]?((0|[1-9]\d*)(\.\d*)?)?$")

cas = [("", True, False), ("-", True, False), ("0", True, True),
       ("12", True, True), ("12.", True, False), ("12.5", True, True),
       ("012", False, False), ("1.2.", False, False), ("--", False, False)]

for texte, debut, complet in cas:
    d = PREFIX.fullmatch(texte) is not None
    c = COMPLETE.fullmatch(texte) is not None
    ok = "OK" if (d, c) == (debut, complet) else "FAUX"
    print(f"{ok:4} {texte!r:8} début={d} complet={c}")