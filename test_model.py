from transformers import AutoTokenizer, AutoModelForCausalLM

model_name = "Qwen/Qwen3-0.6B"

tokenizer = AutoTokenizer.from_pretrained(model_name)

print("Tokenizer loaded!")

model = AutoModelForCausalLM.from_pretrained(model_name)

print("Model loaded!")