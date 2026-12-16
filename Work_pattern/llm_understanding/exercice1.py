import time
from llm_sdk import Small_LLM_Model


def tokenized():
    model = Small_LLM_Model()
    human_language = "Hello"
    durations = []
    
    # for i in range(10):
    debut = time.perf_counter()
    encode = model.encode(human_language)
    ids = []
    for e in encode[0]:
        ids.append(int(e))

    logits = model.get_logits_from_input_ids(ids)
    best = max(range(len(logits)), key=lambda i: logits)
    print(best)

    decode = model.decode(best)

    duration = time.perf_counter() - debut
    durations.append(duration)

    human_language += decode
        # i += 1
        # if '.' in decode:
        #     answer = human_language
        #     break
    answer = human_language
    total_time = sum(durations)
    minutes, seconds = divmod(total_time, 60)
    print(f"Exo 1.1:\nLes tokens: {encode}")
    print("Exo 1.2: Les logits")
    for logit in logits:
        print(f"{logit}: {model.decode(logit)}")
    print("Exo 1.3: Resultat de la boucle")
    print(f"Answer: {answer}\n")
    print(f"Total duration: {int(minutes)}min {seconds:.2f}s")

    

if __name__ == "__main__":
    print("=== Exercice 1 ===\n")
    tokenized()
