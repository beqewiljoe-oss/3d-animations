"""Native-speaker and hook check BEFORE the voice:  python tools/script_check.py <reel folder> [model]"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gem
R = sys.argv[1]; C = json.load(open(f'{R}/reel.json')); M = sys.argv[2:3] or ['gemini-3.6-flash', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite']
print(gem.ask_first(M, [{'text': f"""You are a native {C['language']} editor of short vertical videos. Audience: {C['audience']}. The video teaches: {C['teaches']}.
Script, one line per sentence:
""" + '\n'.join(f'{i + 1}. {l["text"]}' for i, l in enumerate(C['lines'])) + """

1) For each line: is it what a native speaker would really say aloud? If not, give the natural version, not longer than the original. Point out book words, literal translations and wrong endings.
2) The first line as a hook 1-10, and two stronger ones that promise only what the script delivers.
3) Any fact that is wrong or doubtful.
4) Where would a viewer leave, and why? Any line that can go without losing the point?
5) Words that a text-to-speech voice may mispronounce. Be brief and strict."""}]))
