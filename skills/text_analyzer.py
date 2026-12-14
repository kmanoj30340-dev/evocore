def run(text):
    words = text.split()
    return f'Words: {len(words)}, Unique: {len(set(words))}'
