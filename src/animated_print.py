#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   animated_print.py                                    :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/01 15:34:59 by haranivo            #+#    #+#            #
#   Updated: 2026/12/01 16:12:36 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Create animated output printt."""

from time import sleep
from rich.console import Console
from rich.text import Text


console = Console()
message = "* Here goes each string for output *"
color = ['purple', 'cyan', 'pink', 'white', 'green']

x = len(message)
while x >= 0:
    text = Text()
    for i, c in enumerate(message):
        text.append(c, style=color[i % len(color)])
    console.print(text, end='\r')
    message = message[1:] + message[0]
    sleep(0.2)
    x -= 1

console.print(text)
