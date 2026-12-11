"""Place Greg's recorded voice-over takes on the scene timeline, build speech-timed captions, burn and mux both cuts.

Each take is trimmed to its speech (leading and trailing silence found with ffmpeg silencedetect at -38 dB, 0.35 s),
placed 0.5 s into its scene, loudness-normalised to -16 LUFS and mixed to stereo AAC. The 60 s cut plays the takes 10%
faster (atempo 1.1) to keep its length. Short take 5 (tolerance) was not recorded; that scene uses the matching sentence
from full take 6, which says the same thing. Captions follow the speech window of each take, split by word count.

    python code/video/mix_voiceover.py <dir with Full_0N / Short_0N takes>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vo_script as V  # noqa: E402

R = Path(__file__).resolve().parents[2]
OUT = R / "deliverables/video"
SEG = R / "work/vseg"
LEAD, TAIL = 0.5, 0.25
STYLE = ("FontName=Inter,Fontsize=9,PrimaryColour=&H00F1EDE4,BackColour=&H90241A0B,BorderStyle=3,Outline=6,Shadow=0,"
         "MarginV=36,Alignment=2")


def speech_window(path):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                               capture_output=True, text=True).stdout)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-38dB:d=0.35", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    sil = []
    for s_, e_ in zip(st, en + [dur] * (len(st) - len(en))):  # merge silences split by sub-0.3 s clicks
        if sil and s_ - sil[-1][1] < 0.3:
            sil[-1] = (sil[-1][0], e_)
        else:
            sil.append((s_, e_))
    st, en = [x for x, _ in sil], [y for _, y in sil]
    a = en[0] if st and st[0] < 0.5 and en else 0.0
    b = st[-1] if st and en[-1] >= dur - 0.5 and st[-1] > a else dur  # a click in the last half second is not speech
    return a, b, dur, sil


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build(cut, scenes, takes, tempo):
    t0, inputs, filters, srt, n, log = 0.0, [], [], [], 1, []
    for k, (sc, d, lines) in enumerate(scenes):
        src, a, b = takes[k]
        a2, b2 = max(0.0, a - 0.12), b + TAIL
        speech = (b2 - a2) / tempo
        assert LEAD + speech <= d + 0.05, (cut, sc, round(speech, 2), d)
        inputs += ["-i", str(src)]
        i = len(inputs) // 2 - 1
        f = f"[{i}:a]atrim={a2:.3f}:{b2:.3f},asetpts=PTS-STARTPTS"
        if tempo != 1.0:
            f += f",atempo={tempo}"
        f += f",adelay={int((t0 + LEAD) * 1000)}:all=1[a{i}]"
        filters.append(f)
        words = [len(x.split()) for x in lines]
        s0, s1 = t0 + LEAD + 0.1 / tempo, t0 + LEAD + (b - a2) / tempo
        cur = s0
        for line, w in zip(lines, words):
            dd = (s1 - s0) * w / sum(words)
            srt.append(f"{n}\n{ts(cur)} --> {ts(cur + dd - 0.04)}\n{line}\n")
            cur += dd
            n += 1
        log.append(dict(cut=cut, scene=sc, take=Path(src).name, scene_start=round(t0, 2), scene_len=d,
                        speech_in_take=[round(a, 2), round(b, 2)], placed_at=round(t0 + LEAD, 2), speech_len=round(speech, 2), tempo=tempo))
        t0 += d
    total = t0
    mix = "".join(f"[a{i}]" for i in range(len(scenes)))
    fc = ";".join(filters) + f";{mix}amix=inputs={len(scenes)}:normalize=0,apad,atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur={total:.3f},atrim=0:{total:.3f},aformat=channel_layouts=stereo[out]"
    wav = SEG / f"{cut}_vo.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", str(wav)], check=True)
    (OUT / f"captions_{cut}.srt").write_text("\n".join(srt))
    return wav, total, log


def main(d):
    d = Path(d)
    f = lambda name: d / f"{name}.m4a.mp4"  # noqa: E731
    full_takes = []
    for k in range(9):
        a, b, _, sil = speech_window(f(f"Full_{k + 1:02d}"))
        if k == 2:  # "Too late": drop the final aircraft-lead-time sentence (lead time not confirmed); end at the last internal pause
            b = [s for s, e in sil if a < s < b][-1]
        full_takes.append((f(f"Full_{k + 1:02d}"), a, b))
    short_takes = []
    for k in range(7):
        if k == 4:  # tolerance: no Short_05; use full take 6 after its opening question
            a, b, _, sil = speech_window(f("Full_06"))
            gap = [e for s, e in sil if s > a + 0.5]
            short_takes.append((f("Full_06"), gap[0] if gap else a, b))
            continue
        a, b, _, _ = speech_window(f(f"Short_{k + 1:02d}"))
        short_takes.append((f(f"Short_{k + 1:02d}"), a, b))
    logs = []
    for cut, scenes, takes, tempo, name in (("full", V.FULL, full_takes, 1.0, "2min"), ("short", V.SHORT, short_takes, 1.1, "60s")):
        wav, total, log = build(cut, scenes, takes, tempo)
        logs += log
        pic = SEG / f"{cut}_picture.mp4"
        cap = SEG / f"{cut}_cap.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(pic), "-vf", f"subtitles={OUT / f'captions_{cut}.srt'}:force_style='{STYLE}'",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-an", str(cap)], check=True)
        for src, out in ((cap, OUT / f"ATLANTEON_Constellation_v3_Video_{name}.mp4"), (pic, OUT / f"ATLANTEON_Constellation_v3_Video_{name}_nocaptions.mp4")):
            tmp = out.with_name("tmp_" + out.name)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                            "-af", "apad", "-t", f"{total:.3f}", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)], check=True)
            tmp.rename(out)
        print(cut, "done", round(total, 1), "s")
    (OUT / "voiceover_placement.json").write_text(json.dumps(logs, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
