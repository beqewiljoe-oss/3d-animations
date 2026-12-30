"""Voice take:  python tools/voice.py <reel folder> [take=1] [voice]  -> <reel>/vo/take<N>.wav + what a listener model heard
Reads reel.json: lines (id, text, how), language, voice, scene, style. Two takes are enough: compare, keep the better one."""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gem
R = sys.argv[1]; k = sys.argv[2] if len(sys.argv) > 2 else '1'; C = json.load(open(f'{R}/reel.json')); V = sys.argv[3] if len(sys.argv) > 3 else C['voice']; L = C['lines']; os.makedirs(f'{R}/vo', exist_ok=True); f = f'{R}/vo/take{k}.wav'
mood = {'1': 'The first paragraph starts at once: sure and close to the microphone.', '2': 'The first paragraph starts at once with energy, as if telling a friend something surprising, but not loud.'}.get(k, '')
P = f"""# AUDIO PROFILE: {C.get('narrator', 'a young narrator, voice of short 3D science and curiosity videos')}
## THE SCENE: {C['scene']}
### DIRECTOR'S NOTES
Say the lines exactly as written, word for word, one time only, then stop. A clear pause of about one second between paragraphs.
Delivery: {C.get('style', 'confident, matter-of-fact with quiet curiosity; every sentence pulls you to the next one. No shouting, no advert voice, no giggling.')}
{mood}
""" + ' '.join(f'Paragraph {i + 1}: {l["how"]}.' for i, l in enumerate(L) if l.get('how')) + f"""
Pacing: fast, crystal clear, no dragging. Language: {C['language']}, native accent. {C.get('pronounce', '')}
#### TRANSCRIPT
""" + '\n\n'.join(l['text'] for l in L)
n = gem.tts(P, V, f, model=C.get('tts_model', 'gemini-3.8-flash-tts'))[0]; want = sum(len(l['text']) for l in L) / 13 + len(L); print(k, V, round(n, 1), 's')
if n > 1.5 * want: print(f'WARNING: about {want:.0f} s was expected. The model probably read the script twice; align.py --until=SEC can use the first reading.')
print(gem.ask('gemini-3.5-flash-lite', [gem.inline_audio(f), {'text': f"The script ({C['language']}):\n" + '\n'.join(l['text'] for l in L) + '\n\nWrite down exactly what you hear, one line per utterance with start-end seconds, repeats included, to the very end of the file. Then list every word that is wrong, missing, doubled, slurred or mispronounced, with its time. Then rate the first line as a hook 1-10 and how natural the pronunciation is 1-10. Brief.'}], timeout=90))
