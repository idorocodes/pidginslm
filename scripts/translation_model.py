from transformers import M2M100Tokenizer

tokenizer = M2M100Tokenizer.from_pretrained("facebook/m2m100_418M")

# Print all supported language codes
print(list(tokenizer.lang_code_to_id.keys()))