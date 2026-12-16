import time
from llm_sdk import Small_LLM_Model


def tokenized():
    model = Small_LLM_Model()
    human_language = "hello my name is "
    durations = []
    
    while True:
        debut = time.perf_counter()
        encode = model.encode(human_language)
        ids = []
        for e in encode[0]:
            ids.append(int(e))

        logits = model.get_logits_from_input_ids(ids)
        best = max(range(len(logits)), key=lambda i: logits)
        try:
            decode = model.decode([int(best)])
        except Exception:
            decode = "(null)"
        duration = time.perf_counter() - debut
        durations.append(duration)

        human_language += decode
        if decode in '.!?':
            answer = human_language
            break
    
    answer = human_language
    total_time = sum(durations)
    print(durations)
    minutes, seconds = divmod(total_time, 60)
    print(f"Exo 1.1:\nLes tokens: {encode}")
    print("Exo 1.2: Les logits")
    for i in range(20):
        try:
            print(f"{logits[i]}: {model.decode(int(logits[i]))}")
        except Exception:
            print(f"{logits[i]}: (null)")
    print("Exo 1.3: Resultat de la boucle")
    print(f"Answer: {answer}\n")
    print(f"Total duration: {int(minutes)}min {seconds:.2f}s")

    

if __name__ == "__main__":
    print("=== Exercice 1 ===\n")
    tokenized()
