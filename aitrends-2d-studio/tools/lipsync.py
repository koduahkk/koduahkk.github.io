#!/usr/bin/env python3
"""Lip sync: mouth shapes for every spoken character line, timed to the real voiceover.

  python3 tools/lipsync.py --project projects/<slug>

Reads input/script.json (who speaks when), timeline/words.json (word timings) and the voiceover WAV. Each word's
spelling becomes a run of mouth shapes (visemes) spread over the word's time, and the loudness of the voice at that
moment sets how wide the mouth opens. Narrator lines are skipped (no one on screen says them).
Visemes (Preston Blair set): A (ah, i), E (ee, eh), O (oh), U (oo, w, q), MBP (closed lips), FV (teeth on lip),
L (l, th: tongue up), C (other consonants: teeth almost shut), rest (between words).
Output: timeline/visemes.json  {"fps": 48, "speakers": {who: [[t, viseme, open], ...]}}, read by engine/lipsync.js.
"""
import argparse, json, pathlib, re, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIGRAPHS = [('th', 'L'), ('sh', 'C'), ('ch', 'C'), ('ph', 'FV'), ('wh', 'U'), ('qu', 'U'), ('oo', 'U'), ('ou', 'O'), ('ow', 'O'), ('oa', 'O'),
            ('ee', 'E'), ('ea', 'E'), ('ai', 'A'), ('ay', 'E'), ('igh', 'A'), ('ck', 'C'), ('ng', 'C')]
LETTER = {'a': 'A', 'i': 'A', 'e': 'E', 'y': 'E', 'o': 'O', 'u': 'U', 'w': 'U', 'q': 'U', 'm': 'MBP', 'b': 'MBP', 'p': 'MBP', 'f': 'FV', 'v': 'FV', 'l': 'L'}
VOWELS = {'A', 'E', 'O', 'U'}
NUM = {'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine'}

def visemes(word):
    w = re.sub(r'\d', lambda m: NUM[m.group()], word.lower())
    w = re.sub(r"[^a-z]", '', w)
    if len(w) > 2 and w.endswith('e') and w[-2] not in 'aeiou': w = w[:-1]   # silent final e
    out, i = [], 0
    while i < len(w):
        for d, v in DIGRAPHS:
            if w.startswith(d, i): out.append(v); i += len(d); break
        else:
            c = w[i]; out.append(LETTER.get(c, 'C')); i += 1
    merged = []   # repeated shapes merge; doubled consonants don't stutter
    for v in out:
        if not merged or merged[-1] != v: merged.append(v)
    return merged or ['C']

def envelope(wav_path, fps):
    with wave.open(str(wav_path)) as f:
        n, sr, ch, sw = f.getnframes(), f.getframerate(), f.getnchannels(), f.getsampwidth()
        a = np.frombuffer(f.readframes(n), dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float32)
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    hop = int(sr / fps); m = len(a) // hop
    rms = np.sqrt((a[:m * hop].reshape(m, hop) ** 2).mean(1) + 1e-9)
    return rms

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--project', required=True); ap.add_argument('--fps', type=int, default=48)
    a = ap.parse_args(); P = ROOT / a.project
    cfg = json.loads((P / 'config.json').read_text()); fps = a.fps
    lines = json.loads((P / 'input' / 'script.json').read_text())
    words = json.loads((P / 'timeline' / 'words.json').read_text())['words']
    env = envelope(P / cfg.get('voiceover', 'input/voiceover.wav'), fps)
    out = {}
    for ln in lines:
        who = ln['speaker'].strip().lower()
        if who == 'narrator': continue
        ws = [w for w in words if w['start'] >= ln['start'] - 0.05 and w['end'] <= ln['end'] + 0.05]
        if not ws: continue
        i0, i1 = int(ln['start'] * fps), int(ln['end'] * fps) + 1
        seg = env[i0:i1]; lo, hi = np.percentile(seg, 20), np.percentile(seg, 95) + 1e-6
        loud = lambda t: float(np.clip((env[min(len(env) - 1, int(t * fps))] - lo) / (hi - lo), 0, 1))
        keys = [[round(ln['start'] - 0.12, 3), 'rest', 0]]
        for j, w in enumerate(ws):
            vs = visemes(w['word']); wt = [2.0 if v in VOWELS else 1.0 for v in vs]
            t0, dur = w['start'], max(0.06, w['end'] - w['start']); acc = 0
            for v, k in zip(vs, wt):
                t = t0 + dur * acc / sum(wt); acc += k
                tm = t + dur * k / sum(wt) * 0.5   # loudness in the middle of this sound
                op = 0.0 if v == 'MBP' else round(0.35 + 0.65 * loud(tm), 2) if v in VOWELS else round(0.3 + 0.4 * loud(tm), 2)
                keys.append([round(t - 0.03, 3), v, op])   # the mouth leads the sound a little
            gap = (ws[j + 1]['start'] - w['end']) if j + 1 < len(ws) else 1
            if gap > 0.09: keys.append([round(w['end'], 3), 'rest', 0])
        keys.append([round(ln['end'], 3), 'rest', 0])
        out.setdefault(who, []).extend(keys)
    for k in out: out[k].sort(key=lambda x: x[0])
    (P / 'timeline' / 'visemes.json').write_text(json.dumps({'fps': fps, 'speakers': out}))
    print(f'lipsync: {sum(len(v) for v in out.values())} mouth keys for {len(out)} speakers -> timeline/visemes.json')

if __name__ == '__main__': main()
