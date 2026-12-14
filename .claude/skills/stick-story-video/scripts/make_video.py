#!/usr/bin/env python3
"""Render a stick-figure "what if" story video from a storyboard JSON.

    python3 make_video.py storyboard.json out.mp4 [--voice espeak|elevenlabs|files|none]
                          [--res 1920x1080] [--fps 30] [--music auto|none|path] [--preview]

Pipeline: narration per shot -> shot durations -> cairo frames -> ffmpeg (H.264 + AAC).
See ../references/storyboard-schema.md for every field.
"""
import argparse, json, math, os, random, subprocess, sys, tempfile, wave, shutil
import numpy as np
import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stickfig as sf

SR = 44100


# ------------------------------------------------------------------ audio helpers
def read_wav(path):
    """Decode any audio file to mono float32 @ SR using ffmpeg."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def tts(text, out, engine, vcfg):
    if engine == "espeak":
        voice = vcfg.get("espeak_voice", "en-us+m3")
        subprocess.run(["espeak-ng", "-v", voice, "-s", str(vcfg.get("wpm", 172)), "-p", str(vcfg.get("pitch", 32)),
                        "-w", out, text], check=True)
    elif engine == "elevenlabs":
        import urllib.request
        key = os.environ.get("ELEVENLABS_API_KEY")
        if not key:
            sys.exit("ELEVENLABS_API_KEY not set (or use --voice espeak)")
        vid = vcfg.get("voice_id", "pNInz6obpgDQGcFmaJgB")   # 'Adam': deep, calm narrator
        body = json.dumps({"text": text, "model_id": vcfg.get("model_id", "eleven_multilingual_v2"),
                           "voice_settings": {"stability": vcfg.get("stability", 0.55),
                                              "similarity_boost": 0.8, "style": vcfg.get("style", 0.15)}}).encode()
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}", data=body,
                                     headers={"xi-api-key": key, "Content-Type": "application/json",
                                              "Accept": "audio/mpeg"})
        mp3 = out + ".mp3"
        with urllib.request.urlopen(req) as r, open(mp3, "wb") as f:
            f.write(r.read())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, out], check=True)
    else:
        raise ValueError(engine)


FEMALE_HAIR = ("long", "bun", "ponytail")
ESPEAK_CAST = {"f": [("en-us+f3", 62), ("en-us+f4", 72), ("en-us+f2", 55)],
               "m": [("en-us+m2", 62), ("en-us+m1", 70), ("en-us+m4", 58), ("en-us+m7", 75)],
               "kid": [("en-us+m3", 95), ("en-us+f5", 90)]}
# ElevenLabs built-in ("default") voices: usable via the API on every plan, including free.
# Voice Library voices need a paid plan. Override per storyboard with "voice": {"cast": {"m": [...], "f": [...]}}.
ELEVEN_CAST = {"f": ["cgSgspJ2msm6clMCkdW9", "EXAVITQu4vr4xnSDxMaL", "FGY2WhTYpPnrIDTdsKH5"],   # Jessica, Sarah, Laura
               "m": ["TX3LPaxmHKxFdv7VOQHJ", "IKne3meq5aSn9XLyUdCD", "nPczCjzI2devNBz1zQrb", "cjVigY5qzO86Huf0OWal"],  # Liam, Charlie, Brian, Eric
               "kid": ["pFZP5JQG7iQjIQuC4Bku", "Xb7hH8MSUJpSbSDYk0k2"]}   # Lily, Alice


def cast_voices(characters, narrator):
    """Give every character a distinct voice (explicit `voice` in the spec wins).
    Group comes from spec `voice_type` (f / m / kid) or is guessed from the hair."""
    used = {"f": 0, "m": 0, "kid": 0}
    out = {}
    for name, spec in characters.items():
        v = dict(spec.get("voice", {}))
        g = spec.get("voice_type") or ("kid" if spec.get("hair") == "spiky" else
                                       "f" if spec.get("hair") in FEMALE_HAIR or spec.get("skirt") else "m")
        i = used[g]; used[g] += 1
        ev, pitch = ESPEAK_CAST[g][i % len(ESPEAK_CAST[g])]
        v.setdefault("espeak_voice", ev); v.setdefault("pitch", pitch)
        v.setdefault("wpm", 185 if g == "kid" else 175)
        pool = (narrator.get("cast") or {}).get(g) or ELEVEN_CAST[g]
        v.setdefault("voice_id", pool[i % len(pool)])
        for k in ("model_id",):
            if k in narrator:
                v.setdefault(k, narrator[k])
        v.setdefault("stability", 0.4); v.setdefault("style", 0.45)   # characters: more expressive than narrator
        out[name] = v
    return out


def bubbles_of(shot):
    if shot.get("bubbles"):
        return shot["bubbles"]
    return [shot["bubble"]] if shot.get("bubble") else []


def trim(clip):
    nz = np.nonzero(np.abs(clip) > 0.01)[0]
    return clip[max(0, nz[0] - 200): nz[-1] + 800] if len(nz) else clip


def synth_music(dur, seed=7):
    """Soft, curious minor-key bed: pad chords + sparse pluck arpeggio. Kept quiet under the voice."""
    rnd = random.Random(seed)
    n = int(dur * SR) + SR
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    bpm = 84
    bar = 4 * 60 / bpm
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]  # Am F C G
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    for b in range(int(dur / bar) + 2):
        ch = prog[b % 4]
        s0, s1 = int(b * bar * SR), int((b + 1) * bar * SR)
        if s0 >= n:
            break
        seg = t[s0:min(s1, n)] - b * bar
        env = np.minimum(1, seg / 0.6) * np.minimum(1, (bar - seg) / 0.6)
        for m in ch:
            out[s0:s0 + len(seg)] += 0.05 * env * (np.sin(2 * np.pi * f(m - 12) * seg) + 0.3 * np.sin(2 * np.pi * f(m) * seg))
        for k in range(8):                    # eighth-note pluck, some skipped
            if rnd.random() < 0.35:
                continue
            m = ch[k % 3] + (12 if k % 4 == 3 else 0)
            p0 = s0 + int(k * bar / 8 * SR)
            L = min(int(0.6 * SR), n - p0)
            if L <= 0:
                continue
            pt = np.arange(L) / SR
            out[p0:p0 + L] += 0.06 * np.exp(-pt * 6) * np.sin(2 * np.pi * f(m) * pt) * (1 + 0.5 * np.sin(2 * np.pi * f(m) * 2 * pt))
    # gentle low-pass + fade
    y = np.convolve(out, np.ones(12, np.float32) / 12, "same")
    fade = np.minimum(1, np.minimum(t / 1.5, (dur + 1 - t) / 2.0)).clip(0, 1)
    return (y * fade)[:int(dur * SR)]


def pop_sfx():
    L = int(0.09 * SR); tt = np.arange(L) / SR
    return (0.35 * np.exp(-tt * 45) * np.sin(2 * np.pi * (900 - 4000 * tt) * tt)).astype(np.float32)


def typing_sfx(dur, cps):
    L = int(dur * SR); x = np.zeros(L, np.float32); rnd = np.random.default_rng(3)
    for i in range(int(dur * cps)):
        p = int(i / cps * SR); k = min(int(0.012 * SR), L - p)
        if k > 0:
            x[p:p + k] += 0.05 * rnd.standard_normal(k) * np.exp(-np.arange(k) / (0.003 * SR))
    return x


# ------------------------------------------------------------------ geometry
def base_unit(W, H):
    return min(H, W * 1.25) / 1000.0


def head_point(c, W, H, scene, closeup=False):
    """(x, y_top_of_head, u, facing) for bubble/label anchoring."""
    bu = base_unit(W, H)
    if closeup:
        u = bu * c.get("scale", 4.2)
        feet = H * 0.5 + 303 * u
    else:
        u = bu * c.get("scale", 1.6)
        feet = H * c.get("y", sf.GROUND.get(scene, 0.88))
    sitting = c.get("sit", False)
    hy = feet - (240 if sitting else 303) * u
    return W * c.get("x", 0.5), hy, u, feet, c.get("facing", 1)


# ------------------------------------------------------------------ rendering
def render_bg(scene, W, H, seed):
    fn, blur = sf.BACKGROUNDS.get(scene, sf.BACKGROUNDS["paper"])
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    fn(ctx, W, H, random.Random(seed))
    if blur:
        from PIL import Image, ImageFilter
        surf.flush()
        arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
        im = Image.fromarray(arr[:, :, :3]).filter(ImageFilter.GaussianBlur(blur * H / 1080))
        arr[:, :, :3] = np.asarray(im)
        surf = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_RGB24, W, H)
    return surf


def draw_shot(ctx, shot, t, dur, W, H, chars, title, bg, gtime):
    scene = shot.get("scene", "paper")
    prog = t / max(dur, 0.01)
    cam = shot.get("camera", "push")
    z = {"push": 1 + 0.06 * sf.ease(prog), "pull": 1.07 - 0.06 * sf.ease(prog), "static": 1.0,
         "punch": 1.12 if t > 0.0 else 1.0}.get(cam, 1.0)
    fx, fy = shot.get("focus", [0.5, 0.5])
    ctx.save()
    ctx.translate(fx * W, fy * H); ctx.scale(z, z); ctx.translate(-fx * W, -fy * H)
    ctx.set_source_surface(bg, 0, 0); ctx.paint()
    bu = base_unit(W, H)
    ground = H * sf.GROUND.get(scene, 0.88)
    def props(layer):
        for p in shot.get("props", []):
            if p.get("layer", "back") == layer:
                sf.prop(ctx, p["kind"], W * p.get("x", 0.5), H * p.get("y", sf.GROUND.get(scene, 0.88)),
                        bu * p.get("scale", 1.6), t, p.get("text"))
    props("back")
    bubs = bubbles_of(shot)
    speaking = {b["who"] for b in bubs
                if 0 <= t - b.get("_at", b.get("at", 0.25)) <= b.get("_len", len(b["text"]) / b.get("cps", 24)) + 0.1}
    current = None                     # one bubble on screen at a time: the latest one that has started
    for b in bubs:
        if t >= b.get("_at", b.get("at", 0.25)) - 0.0001:
            current = b
    # full-body cast
    for c in shot.get("cast", []):
        ch = chars[c["who"]]
        x, hy, u, feet, facing = head_point(c, W, H, scene)
        walk = 0.0
        if "from_x" in c:
            wt = c.get("walk_time", 1.2)
            k = sf.ease(t / wt)
            x = W * (c["from_x"] + (c.get("x", 0.5) - c["from_x"]) * k)
            walk = t * 1.7 if t < wt else 0.0
        talking = c.get("talk", False) or c["who"] in speaking
        ch.draw(ctx, x, feet, u, gtime, pose=c.get("pose", "sit" if c.get("sit") else "stand"),
                face=c.get("face", "neutral"), facing=facing, talking=talking, walk=walk,
                sweat=c.get("sweat", False), mark=c.get("mark"), sitting=c.get("sit", False),
                tag=c.get("tag"), tag_to=c.get("tag_to"), tag_at=c.get("tag_at", 1.0))
        if c.get("label"):
            sf.name_label(ctx, x, feet + 12 * bu, c["label"], H, t - 0.2)
    props("front")
    # close-up (big head + shoulders, the reaction shot)
    cu = shot.get("closeup")
    if cu:
        ch = chars[cu["who"]]
        x, hy, u, feet, facing = head_point(cu, W, H, scene, closeup=True)
        talking = cu.get("talk", False) or cu["who"] in speaking
        ch.draw(ctx, x, feet, u, gtime, pose=cu.get("pose", "stand"), face=cu.get("face", "neutral"),
                facing=facing, talking=talking, sweat=cu.get("sweat", False), mark=cu.get("mark"),
                tag=cu.get("tag"), tag_to=cu.get("tag_to"), tag_at=cu.get("tag_at", 1.0))
        if cu.get("label"):
            sf.name_label(ctx, x, H * 0.92, cu["label"], H, t - 0.2)
    if current:
        bubble = current
        who = bubble["who"]
        src = cu if (cu and cu["who"] == who) else next((c for c in shot.get("cast", []) if c["who"] == who), None)
        if src is not None:
            x, hy, u, feet, facing = head_point(src, W, H, scene, closeup=src is cu)
            side = bubble.get("side", facing)
            sf.speech_bubble(ctx, x + side * 38 * u, hy + 10 * u, bubble["text"], H,
                             t - bubble.get("_at", bubble.get("at", 0.25)), side,
                             bubble.get("_cps", bubble.get("cps", 24)))
    ctx.restore()
    # ---- info-card content (not affected by camera)
    if shot.get("heading"):
        sf.card_heading(ctx, W, H, shot["heading"], t)
    if shot.get("icon"):
        icons = shot["icon"] if isinstance(shot["icon"], list) else [shot["icon"]]
        n = len(icons)
        for i, ic in enumerate(icons):
            spec = ic if isinstance(ic, dict) else {"kind": ic, "text": shot.get("icon_text"), "color": shot.get("icon_color")}
            cx = W * (0.5 + (i - (n - 1) / 2) * 0.28)
            sf.icon(ctx, spec["kind"], cx, H * 0.55, H * spec.get("size", 0.6 if spec["kind"] == "phone" else 0.36), t - 0.15 - i * 0.35,
                    spec.get("text"), spec.get("color"))
    if shot.get("title"):
        sf.title_card(ctx, W, H, shot["title"], t, shot.get("sub"))
    if shot.get("clock"):
        sf.clock_card(ctx, W, H, shot["clock"], t - 0.1, shot.get("clock_pos", "left"))
    if title and scene not in ("paper",) and not shot.get("hide_title"):
        sf.title_tag(ctx, W, H, title)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("storyboard"); ap.add_argument("out")
    ap.add_argument("--voice", default=None, help="espeak | elevenlabs | files | none (default: storyboard voice.engine or espeak)")
    ap.add_argument("--res", default=None); ap.add_argument("--fps", type=int, default=None)
    ap.add_argument("--music", default=None, help="auto | none | path to a music file")
    ap.add_argument("--preview", action="store_true", help="half resolution, 15 fps, fast encode")
    ap.add_argument("--stills", default=None, help="write one PNG per shot (mid-point) to this dir and exit")
    ap.add_argument("--export", default=None, help="write voiceover.wav + cues.json + shots.json (timed) to this dir for an external renderer, then exit")
    ap.add_argument("--timings", default=None, help="write shot start times (for YouTube chapters) to this file")
    a = ap.parse_args()

    sb = json.load(open(a.storyboard))
    base_dir = os.path.dirname(os.path.abspath(a.storyboard))
    W, H = map(int, (a.res or sb.get("res", "1920x1080")).split("x"))
    fps = a.fps or sb.get("fps", 30)
    if a.preview:
        W, H, fps = W // 2, H // 2, 15
    vcfg = sb.get("voice", {})
    engine = a.voice or vcfg.get("engine", "espeak")
    music = a.music or sb.get("music", "auto")
    chars = {k: sf.Character(k, v) for k, v in sb.get("characters", {}).items()}
    voices = cast_voices(sb.get("characters", {}), vcfg)
    speak_all = sb.get("speak_bubbles", False)
    shots = sb["shots"]
    tmp = tempfile.mkdtemp(prefix="stickvid_")

    # ---- 1. narration + durations
    voice_clips = []
    for i, s in enumerate(shots):
        line = s.get("line", "").strip()
        clip = None
        if line and engine in ("espeak", "elevenlabs"):
            p = os.path.join(tmp, f"v{i:03d}.wav")
            tts(line, p, engine, vcfg)
            clip = read_wav(p)
        elif engine == "files" and s.get("audio"):
            clip = read_wav(os.path.join(base_dir, s["audio"]))
        if clip is not None:
            clip = trim(clip)
        voice_clips.append(clip)
        speech = len(clip) / SR if clip is not None else len(line.split()) / 3.0
        lead = sb.get("lead", 0.05)
        # --- spoken dialogue: characters say their bubble in their own voice, narrator silent meanwhile
        bubs = bubbles_of(s)
        voiced = [b for b in bubs if b.get("speak", speak_all)]
        d_clips = []
        for j, b in enumerate(voiced):
            dc = None
            if engine in ("espeak", "elevenlabs"):
                p = os.path.join(tmp, f"d{i:03d}_{j}.wav")
                cfg = dict(vcfg); cfg.update(voices.get(b["who"], {}))
                tts(b.get("say", b["text"]), p, engine, cfg)
                dc = trim(read_wav(p))
            elif engine == "files" and b.get("audio"):
                dc = trim(read_wav(os.path.join(base_dir, b["audio"])))
            d_clips.append(dc)
        first = s.get("dialogue_first", False)
        cur = lead + (0.15 if first or not line else speech + 0.2)
        k = 0
        for b in bubs:
            if b in voiced:
                dc = d_clips[k]; k += 1
                dl = len(dc) / SR if dc is not None else max(0.6, len(b.get("say", b["text"]).split()) / 2.8)
                b["_at"] = b.get("at", cur); b["_len"] = dl; b["_clip"] = dc
                b["_cps"] = max(8, min(45, len(b["text"]) / max(0.3, dl * 0.85)))   # type in step with the voice
                cur = b["_at"] + dl + 0.2
            else:
                b["_at"] = b.get("at", 0.25 if line else cur)
                b["_len"] = len(b["text"]) / b.get("cps", 24)
                b["_cps"] = b.get("cps", 24)
        s["_narr_at"] = (cur + 0.05) if (first and voiced) else lead
        end_dialog = max([b["_at"] + b["_len"] for b in voiced] or [0])
        end_narr = s["_narr_at"] + (speech if line else 0)
        s["_dur"] = s.get("dur") or max(s.get("min_dur", 1.2), max(end_narr, end_dialog) + sb.get("pad", 0.18))
        s["_speech"] = speech
    total = sum(s["_dur"] for s in shots)
    print(f"{len(shots)} shots, {total:.1f}s, {W}x{H}@{fps}, voice={engine}", file=sys.stderr)
    if a.timings:
        with open(a.timings, "w") as f:
            t0 = 0.0
            for i, s_ in enumerate(shots):
                said = s_.get("line") or " / ".join(f'{b["who"]}: {b["text"]}' for b in bubbles_of(s_)) or s_.get("title", "")
                f.write(f"{int(t0 // 60)}:{int(t0 % 60):02d}\t{i}\t{s_.get('scene', '')}\t{said}\n")
                t0 += s_["_dur"]

    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for i, s in enumerate(shots):
            bg = render_bg(s.get("scene", "paper"), W, H, i)
            surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
            tt = s.get("still_t", min(s["_dur"] * 0.7, 2.5))
            draw_shot(ctx, s, tt, s["_dur"], W, H, chars, sb.get("title"), bg, tt)
            surf.write_to_png(os.path.join(a.stills, f"shot{i:02d}.png"))
        print("stills written to", a.stills)
        return

    # ---- 2. audio mix
    N = int(total * SR) + SR
    vo = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
    t0 = 0.0
    pop = pop_sfx()
    for s, clip in zip(shots, voice_clips):
        p = int((t0 + s["_narr_at"]) * SR)
        if clip is not None:
            vo[p:p + len(clip)] += clip[:N - p]
        if s.get("icon") or s.get("clock"):
            q = int((t0 + 0.15) * SR); fx[q:q + len(pop)] += pop[:N - q]
        for b in bubbles_of(s):
            q = int((t0 + b["_at"]) * SR)
            dc = b.get("_clip")
            if dc is not None:
                vo[q:q + len(dc)] += dc[:N - q] * b.get("gain", 1.0)
            ty = typing_sfx(len(b["text"]) / b["_cps"], b["_cps"]) * (0.35 if dc is not None else 1.0)
            fx[q:q + len(pop)] += 0.6 * pop[:N - q]; fx[q:q + len(ty)] += ty[:N - q]
        t0 += s["_dur"]
    peak = np.abs(vo).max() or 1
    vo = vo / peak * 0.89
    mix = vo + fx * 0.5
    if music != "none":
        m = synth_music(total) if music == "auto" else read_wav(os.path.join(base_dir, music) if not os.path.isabs(music) else music)
        m = np.resize(m, int(total * SR)) if len(m) < total * SR else m[:int(total * SR)]
        m = m / (np.abs(m).max() or 1) * 0.15                  # ~ -16 dB under the voice
        env = np.abs(vo[:len(m)]) > 0.02                       # light ducking while narrating
        duck = np.convolve(env.astype(np.float32), np.ones(4410) / 4410, "same")
        mix[:len(m)] += m * (1 - 0.35 * np.clip(duck * 3, 0, 1))
    mix = mix[:int(total * SR) + int(0.3 * SR)]
    audio_path = os.path.join(tmp, "mix.wav"); write_wav(audio_path, mix * 0.95)

    if a.export:
        os.makedirs(a.export, exist_ok=True)
        write_wav(os.path.join(a.export, "voiceover.wav"), np.concatenate([np.zeros(int(0.0 * SR), np.float32), vo[:int(total * SR)]]) * 0.95)
        cues, out_shots, t0 = [], [], 0.0
        for i, s_ in enumerate(shots):
            if s_.get("line", "").strip():
                st = t0 + s_["_narr_at"]
                cues.append({"start": round(st, 3), "end": round(st + s_["_speech"], 3), "text": s_["line"].strip(), "speaker": "narrator", "shot": i})
            for b in bubbles_of(s_):
                if b.get("_clip") is not None:
                    st = t0 + b["_at"]
                    cues.append({"start": round(st, 3), "end": round(st + b["_len"], 3), "text": b.get("say", b["text"]), "speaker": b["who"], "shot": i})
            clean = {k: v for k, v in s_.items() if not k.startswith("_")}
            clean["bubbles"] = [{k: v for k, v in b.items() if k != "_clip"} for b in bubbles_of(s_)]
            clean.pop("bubble", None)
            out_shots.append({"index": i, "start": round(t0, 3), "end": round(t0 + s_["_dur"], 3), **clean})
            t0 += s_["_dur"]
        cues.sort(key=lambda c: c["start"])
        json.dump(cues, open(os.path.join(a.export, "cues.json"), "w"), indent=1)
        json.dump({"title": sb.get("title"), "duration": round(total, 3), "characters": sb.get("characters", {}),
                   "shots": out_shots}, open(os.path.join(a.export, "storyboard_timed.json"), "w"), indent=1)
        print("exported to", a.export)
        return

    # ---- 3. frames -> ffmpeg
    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(fps),
           "-i", "-", "-i", audio_path, "-c:v", "libx264", "-preset", "veryfast" if a.preview else "medium",
           "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out]
    proc = subprocess.Popen(enc, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    gt = 0.0
    for i, s in enumerate(shots):
        bg = render_bg(s.get("scene", "paper"), W, H, sb.get("seed", 1) + (0 if s.get("scene") in ("office", "street", "kitchen", "city") else i))
        nf = int(round(s["_dur"] * fps))
        for f in range(nf):
            t = f / fps
            ctx.set_source_rgb(0, 0, 0); ctx.paint()
            draw_shot(ctx, s, t, s["_dur"], W, H, chars, sb.get("title"), bg, gt + t)
            surf.flush(); proc.stdin.write(bytes(surf.get_data()))
        gt += s["_dur"]
        print(f"  shot {i + 1}/{len(shots)} [{s.get('scene')}] {s['_dur']:.2f}s", file=sys.stderr)
    proc.stdin.close(); proc.wait()
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
