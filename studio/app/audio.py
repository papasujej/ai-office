"""Speech, timing, music and loudness. Models load inside a call and are released after it (16 GB machine)."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

import numpy as np

from team import host

ROOT=Path(__file__).resolve().parent

from team.core import MODELS as _M
MODELS={'whisper':_M/'whisper'}
VOICE_RATE = 24000
MIX_RATE = 48000


def ffmpeg():
    return host.tool("ffmpeg") or "ffmpeg"


def sha(*parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:12]


def decode(path, rate=16000):
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-ar", str(rate), "-ac", "1", "-f", "f32le", "-"],
                         capture_output=True, check=True, **host.flags()).stdout
    return np.frombuffer(raw, dtype=np.float32)


# ---- narration -----------------------------------------------------------------

def trim(x, threshold=0.01, pad=0.04):
    """Cut leading and trailing near-silence, keeping a small pad."""
    loud = np.flatnonzero(np.abs(x) > threshold)
    if not len(loud):
        return x
    a = max(0, loud[0] - int(pad * VOICE_RATE))
    b = min(len(x), loud[-1] + int(pad * VOICE_RATE * 2))
    return x[a:b]


class Ears:
    """faster-whisper with word timings, CPU int8 (0.6 s for a 6 s clip on the M4)."""

    def __init__(self):
        from faster_whisper import WhisperModel
        home = Path(MODELS["whisper"])
        safe = host.narrow(home)
        # without a plain path the model is read here and handed over from memory
        files = {} if safe else {"files": {f.name: f.read_bytes() for f in home.iterdir() if f.suffix != ".part" and f.is_file()}}
        self.model = WhisperModel(safe or str(home), device="cpu", compute_type="int8", **files)

    def words(self, path, prompt=None):
        audio = decode(path)
        segments, _ = self.model.transcribe(audio, language="en", word_timestamps=True, beam_size=5,
                                            initial_prompt=prompt, vad_filter=False, condition_on_previous_text=False)
        return [{"w": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3),
                 "p": round(float(w.probability), 3)}
                for s in segments for w in (s.words or [])]

    def align(self, sound, text):
        """Where each written word sits in a recording (16 kHz samples) that is known to say exactly this text.
        For languages that the listener cannot recognise: the words are given and only their times are looked for."""
        from faster_whisper.audio import pad_or_trim
        from faster_whisper.tokenizer import Tokenizer
        m, f = self.model, self.model.feature_extractor(sound)
        tok = Tokenizer(m.hf_tokenizer, m.model.is_multilingual, task="transcribe", language="en")
        got = m.find_alignment(tok, [tok.encode(" " + text)], m.encode(pad_or_trim(f)), f.shape[-1])[0]
        out, i, have = [], 0, ""
        for word in text.split():  # the pieces are put together again into the words as they are written
            mine = []
            while i < len(got) and len(have) < len(word):
                have += got[i]["word"].strip()
                mine.append(got[i])
                i += 1
            have = have[len(word):]
            a, b = (float(mine[0]["start"]), float(mine[-1]["end"])) if mine else (out[-1]["end"],) * 2 if out else (0.0, 0.0)
            out.append({"text": word, "start": round(a, 3), "end": round(max(a, b), 3)})
        return out


# ---- loudness ------------------------------------------------------------------

def loudness(path):
    """Integrated loudness (LUFS), true peak (dBTP) and range (LU) with ffmpeg's ebur128 meter."""
    out = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", str(path), "-filter_complex",
                          "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", **host.flags()).stderr
    summary = out[out.rfind("Summary:"):]
    get = lambda label: float(re.search(label + r":\s+(-?[\d.]+|-inf)", summary).group(1).replace("-inf", "-120"))
    return {"lufs": get("I"), "true_peak": get("Peak"), "lra": get("LRA")}


def normalise(src, dst, lufs=-14.0, tp=-1.5, lra=9):
    """Two-pass loudnorm to a 48 kHz stereo WAV."""
    first = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", str(src), "-af",
                            f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", **host.flags()).stderr
    m = json.loads(first[first.rfind("{"):first.rfind("}") + 1])
    flt = (f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-af", flt, "-ar", str(MIX_RATE), "-ac", "2",
                    "-c:a", "pcm_s24le", str(dst)], check=True, **host.flags())
    got = loudness(dst)
    if got["true_peak"] > tp + 0.5 or got["lufs"] < lufs - 0.5:
        # loudnorm's dynamic fallback can overshoot the peak or land quiet: gain plus an oversampled limiter instead,
        # with the gain corrected from what was measured (the limiter gives back less loudness than the gain adds)
        base, tmp = Path(str(dst) + ".base.wav"), Path(str(dst) + ".lim.wav")
        host.replace(dst, base)
        gain, limit = lufs - got["lufs"], 10 ** ((tp - 0.8) / 20)
        for _ in range(4):
            subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(base), "-af",
                            f"aresample=192000,volume={gain:.2f}dB,alimiter=limit={limit:.4f}:attack=1:release=60:"
                            f"level=disabled,aresample={MIX_RATE}", "-c:a", "pcm_s24le", str(tmp)], check=True, **host.flags())
            got = loudness(tmp)
            if abs(got["lufs"] - lufs) <= 0.3:
                break
            gain += lufs - got["lufs"]
        host.replace(tmp, dst)
        host.drop(base)
    return got


# ---- music -----------------------------------------------------------------------

SCALES = {"minor": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10]}


def write_wav(path, data, rate):
    import soundfile as sf
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), data, rate, subtype="PCM_24" if rate == MIX_RATE else "PCM_16")


def read_wav(path):
    import soundfile as sf
    data, rate = sf.read(str(path), dtype="float32")
    return data, rate


def upsample(x, src=VOICE_RATE, dst=MIX_RATE):
    from scipy.signal import resample_poly
    return resample_poly(x, dst // 1000, src // 1000).astype(np.float32)

import textkit
def word_times(line, heard):
    """Written words of the line with start/end seconds (relative to the line's own audio)."""
    spoken, groups = textkit.to_speech(line["text"])
    expected = [w for g in groups for w in g]
    heard_words, heard_times = [], []
    for h in heard:
        ws = textkit.norm_heard(h["w"]) or [""]
        span = (h["end"] - h["start"]) / len(ws)
        for i, w in enumerate(ws):
            heard_words.append(w)
            heard_times.append((h["start"] + i * span, h["start"] + (i + 1) * span))
    mapping, ratio = textkit.align(expected, heard_words)
    times = [heard_times[mapping[i]] if i in mapping else None for i in range(len(expected))]
    # Fill unmatched words by spreading them between their matched neighbours.
    known = [i for i, x in enumerate(times) if x]
    end_all = heard_times[-1][1] if heard_times else 0.5 * len(expected)
    for i, x in enumerate(times):
        if x:
            continue
        before = max([k for k in known if k < i], default=None)
        after = min([k for k in known if k > i], default=None)
        a = times[before][1] if before is not None else 0.0
        b = times[after][0] if after is not None else end_all
        lo = before if before is not None else -1
        hi = after if after is not None else len(expected)
        frac0, frac1 = (i - lo - 1) / (hi - lo - 1), (i - lo) / (hi - lo - 1)
        times[i] = (a + (b - a) * frac0, a + (b - a) * frac1)
    out, k = [], 0
    for word, group in zip(line["text"].split(), groups):
        n = max(1, len(group))
        seg = times[k:k + n] or [(times[-1][1], times[-1][1])] if times else [(0, 0)]
        out.append({"text": word, "start": round(seg[0][0], 3), "end": round(seg[-1][1], 3)})
        k += len(group)
    return out, ratio


