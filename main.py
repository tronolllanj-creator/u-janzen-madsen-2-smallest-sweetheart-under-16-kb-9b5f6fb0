import json, os, re, sys

MOODS = {
    'happy': 'wonderful',
    'sad': 'comfort',
    'tired': 'cozy',
    'anxious': 'calm',
    'angry': 'vent',
    'excited': 'woohoo',
    'lonely': 'company',
    'bored': 'puzzle'
}

def get_words(text):
    words = []
    current_word = []
    for char in text:
        if char.isalnum():
            current_word.append(char)
        elif current_word:
            words.append("".join(current_word))
            current_word = []
    if current_word:
        words.append("".join(current_word))
    return words

def is_name(word):
    return bool(word and word[0].isupper() and word.lower() != 'i')

def get_names(text):
    return [w for w in get_words(text) if is_name(w)]

def main():
    input_dirs = ['/input', './input']
    path = None
    for d in input_dirs:
        if os.path.isdir(d):
            files = sorted([os.path.join(d, f) for f in os.listdir(d) if f.endswith('.in')])
            if files:
                path = files[0]
                break
    if not path and len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        path = sys.argv[1]

    if path and os.path.isfile(path):
        with open(path, 'r', encoding='utf-8') as f:
            data = json.loads(f.readline())
        base = os.path.splitext(os.path.basename(path))[0]
    else:
        try:
            data = json.loads(sys.stdin.readline())
        except Exception:
            data = {"name": "Alex", "mood": "happy", "history": [], "message": "hi"}
        base = 'default'

    name = data['name']
    mood = data['mood']
    history = data['history']
    message = data['message']

    msg = {w.lower() for w in get_words(message) if len(w) >= 3}
    brought_up_names = set()
    for line in history:
        if line.startswith('user:'):
            u_text = line[5:]
            u_words = {w.lower() for w in get_words(u_text) if len(w) >= 3}
            if any(w in msg for w in u_words):
                for n in get_names(u_text):
                    brought_up_names.add(n)

    mood_word = MOODS.get(mood, 'wonderful')
    
    reply_parts = [name, mood_word] + sorted(list(brought_up_names))
    reply = ' '.join(reply_parts)
    
    # Check last companion line repeat
    last_comp = ""
    for line in reversed(history):
        if line.startswith('companion:'):
            last_comp = line[10:]
            break
            
    if get_words(reply.lower()) == get_words(last_comp.lower()):
        reply += ' again'
        
    msg_names = get_names(message)
    remember = sorted(list(set(msg_names))) if msg_names else []
    
    out_dir = '/output' if os.path.exists('/output') else './output'
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{base}.out")
    
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump({"reply": reply, "remember": remember}, f, ensure_ascii=False)
        f.write('\n')

if __name__ == '__main__':
    main()
