#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   __init__.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/28 07:42:53 by haranivo            #+#    #+#            #
#   Updated: 2026/12/23 07:09:17 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


"""Package formatter for parsing and config collecter."""

try:
    from .model import Prompt, Function_def, Arguments
    from .parser import Loading, ParseError
    from .loader import build_call
    from .generator import Generator
    from .constant import BANNER, FINISH, BYE
except KeyboardInterrupt:
    print("☆꧁༒𝓨𝓸𝓾'𝓿𝓮 𝓳𝓾𝓼𝓽 𝓺𝓾𝓲𝓽 𝓽𝓱𝓮 𝓹𝓻𝓸𝓰𝓻𝓪𝓶𝓶, 𝓼𝓸 𝓼𝓪𝓭༒꧂☆")
    exit(1)
except Exception as e:
    print(f" An error occured while importing modules: {e}")
    exit(1)


__all__ = [
    "Prompt",
    "Function_def",
    "Arguments",
    "Loading",
    "ParseError",
    "build_call",
    "Generator",
    "BANNER",
    "FINISH",
    "BYE"
]
