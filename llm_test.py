#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   llm_test.py                                          :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: haranivo <haranivo@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/09 08:43:40 by haranivo            #+#    #+#            #
#   Updated: 2026/12/09 16:33:48 by haranivo           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Test here."""


from llm_sdk.llm_sdk import Small_LLM_Model  # type: ignored

prompt = "Bonjour."

model = Small_LLM_Model()

valiny = model.encode(prompt)

print(type(valiny))

proba = model.get_logits_from_input_ids([81581, 13])
print(proba)

print(model.decode(proba))