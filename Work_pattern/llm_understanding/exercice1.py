import time
from llm_sdk import Small_LLM_Model


def tokenized():
    model = Small_LLM_Model()
    human_language = "fn_add_number"
    durations = []

    encode = model.encode(human_language)
    ids = [int(e) for e in encode[0]]

    for _ in range(30):
        debut = time.perf_counter()

        logits = model.get_logits_from_input_ids(ids)
        best = max(range(len(logits)), key=lambda i: logits[i])
        ids.append(best)
        try:
            for n in [1089,   84,    1,   76,  652, 5500]:
                decode = model.decode(n)
                print(f"=======> {n} = {decode}")
            break
        except Exception:
            decode = "(null)"
        duration = time.perf_counter() - debut
        durations.append(duration)

        human_language += decode
        if decode in (".", "!", "?"):
            break

    answer = human_language
    total_time = sum(durations)
    print(durations)
    minutes, seconds = divmod(total_time, 60)
    print(f"Exo 1.1:\nLes tokens: {encode}")
    print("Exo 1.2: Les logits")
    print(f"Taille des logits: {len(logits)}")
    top5 = sorted(range(len(logits)), key=lambda i: logits[i], reverse=True)[:5]
    for i in top5:
        print(f"id {i}: {logits[i]:.2f} -> {model.decode([i])!r}")
    print("Exo 1.3: Resultat de la boucle")
    print(f"Answer: {answer}\n")
    print(f"Total duration: {int(minutes)}min {seconds:.2f}s")


if __name__ == "__main__":
    print("=== Exercice 1 ===\n")
    tokenized()
