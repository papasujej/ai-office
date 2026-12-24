"""VoxCPM2 narrator for the studio. Runs inside studio/.venv-narrator, in its own process, offline.

    load(folder)                                                      refuses anything that is not VoxCPM2
    design(description, text, seed)                  -> audio, 48000  a new voice from a written description
    say(text, reference_wav, reference_text,
        style, seed)                                 -> audio, 48000  the same voice, directed for this line

As a worker (python -I voxcpm.py) it reads one JSON request per line and prints one JSON answer per line:

    {"do":"load","model":"/path/to/voxcpm2"}
    {"do":"design","description":"...","text":"...","seed":7,"out":"/path/voice.wav"}
    {"do":"say","text":"...","reference":"/path/voice.wav","style":"...","seed":7,"out":"/path/line.wav"}
    {"do":"quit"}

Every file the worker writes gets a card next to it (same name, .json) that says how it was made. A reference
without a matching card is refused, so a recording of a real person cannot become the narrator by accident."""
import hashlib
import json
import math
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')

RATE = 48000        # what the model returns
STEP = 7680         # samples per model step, 0.16 s
TRIES = 3           # a broken reading is repeated with another seed, never returned

# The only weights this module accepts: size and sha256 as published on Hugging Face (read on 24 December 2026).
WEIGHTS = {
    '8bit': dict(repo='mlx-community/VoxCPM2-8bit', revision='d52725898a0675703f7f9ddc5a4d1a3cdbb99032',
                 config='2597aa6bb87468353e1acfa88c9e3d26e792ba07', files={
                     'model.safetensors': (3221772935, 'c07c59aca742fe8f53384a3da4d8a3b3fd98ddc77066dd4bd35b51e08c34a72f')}),
    '4bit': dict(repo='mlx-community/VoxCPM2-4bit', revision='dc9e5c187858da5f4a13dc4c247e297339216381',
                 config='21a206d1a3980ef09b49d1e880d2d116c066374c', files={
                     'model.safetensors': (2297215329, '25bddc99a7cc6d28214f12dd676ed0afa9b0a805d6477f85c275bb113cb8acee')}),
    'bf16': dict(repo='mlx-community/VoxCPM2-bf16', revision='a7fb80d9056983135a54ca3f71fcc5a637ccddf5',
                 config='8502c6139b3ca6d164ad3fe92af45140664e63ec', files={
                     'model-00001.safetensors': (4286190791, '676b05649d915e63f2291a0b091bd72250785b2448fe14ec81f3566cf5f47950'),
                     'model-00002.safetensors': (669068875, 'adddb9b85026763751beb20ba050aa46ef19b6b55cf6cb6a8c44ac8b06ec5cff')}),
}
TOKENIZER = {'tokenizer.json': '41a5c2a8dba4058dd1ad73fb898abf5e4f64f0f9',
             'tokenizer_config.json': '213f667d43be76ffdf226393fe58375f913747fc',
             'special_tokens_map.json': '8619dda6f3eb6d60d0a1bb274820054e46f41699'}
# What VoxCPM2 is built like, checked again on the model that was really loaded.
BUILD = dict(layers=28, residual=8, width=2048, words=73448)

# The studio's feelings as directions. They steer the voice and are never spoken.
FEEL = dict(
    curious='curious and intrigued, leaning in, pitch rising, lively pace',
    warm='warm and tender, a soft smile in the voice, unhurried',
    hushed='hushed and close, almost a whisper, slow',
    tense='tense and quiet, holding the breath, slow and careful',
    startled='startled, a sudden jump in pitch, fast',
    excited='excited, bright, high energy, fast, big swings in pitch',
    proud='proud and glowing, strong and clear',
    playful='playful and dry, amused, a hidden grin',
    sad='sad and gentle, low, a little shaky, slow',
)


class NotVoxCPM2(Exception):
    """The folder or the loaded model is something else. Nothing may be generated."""


class Refused(Exception):
    """The request cannot be done."""


class Unsteady(Exception):
    """Every try came out broken. Nothing is returned."""


M = None            # the loaded model
INFO = {}           # which weights they are
LAST = {}           # seed and number of tries of the last reading


# ---- proof that this is VoxCPM2 ---------------------------------------------------------------------------------

def digest(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def blob(path):
    """The fingerprint Hugging Face shows for small files."""
    data = Path(path).read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def identify(folder):
    """Which published VoxCPM2 weights are in this folder? Raises NotVoxCPM2 when any file differs."""
    f = Path(folder)
    try:
        config = json.loads((f / 'config.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        raise NotVoxCPM2(f'There is no readable config.json in {f}.') from None
    kind = config.get('model_type') or config.get('architecture') or 'unknown'
    if kind != 'voxcpm2':
        raise NotVoxCPM2(f'This folder holds "{kind}", not VoxCPM2.')
    found = {p.name: p.stat().st_size for p in f.glob('*.safetensors')}
    name = next((n for n, w in WEIGHTS.items() if found == {k: v[0] for k, v in w['files'].items()}), None)
    if not name:
        raise NotVoxCPM2('The weight files are missing, incomplete or not a published VoxCPM2 set: ' +
                         (', '.join(f'{k} ({v:,} bytes)' for k, v in sorted(found.items())) or 'none found') + '.')
    w = WEIGHTS[name]
    for k, want in {'config.json': w['config'], **TOKENIZER}.items():
        if not (f / k).exists() or blob(f / k) != want:
            raise NotVoxCPM2(f'{k} is missing or is not the published file.')
    for k, (_, want) in w['files'].items():
        if digest(f / k) != want:
            raise NotVoxCPM2(f'{k} is damaged or is not the published file.')
    return dict(engine='VoxCPM2', weights=name, repo=w['repo'], revision=w['revision'],
                fingerprint=next(iter(w['files'].values()))[1][:16])


def load(folder):
    """Check the folder, load the model, check the loaded model. Returns what was loaded."""
    global M, INFO
    M, INFO = None, {}
    info = identify(folder)
    import mlx.core as mx
    from mlx_audio.tts.utils import load_model
    m = load_model(Path(folder))
    built = dict(layers=len(m.base_lm.layers), residual=len(m.residual_lm.layers), width=m.args.lm_config.hidden_size,
                 words=m.args.lm_config.vocab_size) if hasattr(m, 'base_lm') else {}
    if type(m).__module__ != 'mlx_audio.tts.models.voxcpm2.voxcpm2' or built != BUILD or m.sample_rate != RATE:
        raise NotVoxCPM2(f'The loaded model is {type(m).__module__} {built}, not VoxCPM2.')
    mx.set_cache_limit(1 << 30)
    M, INFO = m, info
    return info


# ---- words in, sound out ----------------------------------------------------------------------------------------

def plain(text):
    """One line of text. Round brackets would be taken as a direction, so they become commas."""
    text = re.sub(r'[\s,]*[()（）][\s,()（）]*', ', ', str(text or ''))
    return re.sub(r'\s+', ' ', re.sub(r', (?=[.!?…;:])', '', text)).strip(' ,')


def trim(x, before=.08, after=.16):
    """Cut the silence at both ends and nothing else. Soft first and last sounds keep a margin."""
    h = RATE // 100
    n = len(x) // h
    if not n:
        return x
    e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1))
    on = np.flatnonzero(e > max(.0015, e.max() * .01))          # 40 dB below the loudest moment
    if not len(on):
        return x[:0]
    x = x[max(0, on[0] * h - int(before * RATE)):(on[-1] + 1) * h + int(after * RATE)].copy()
    k = min(len(x) // 2, RATE // 200)
    x[:k] *= np.linspace(0, 1, k, dtype='float32')
    x[len(x) - k:] *= np.linspace(1, 0, k, dtype='float32')
    return x


def read(text, direction, seed, steps, cfg, **voice):
    """One clean reading. The direction goes in through the model's own field, never as part of the script."""
    if M is None:
        raise Refused('Load the model first.')
    if not re.search(r'\w', text):
        raise Refused('There are no words to read.')
    import mlx.core as mx
    words = len(re.findall(r"\w[\w'’]*", text))
    most = math.ceil((3 + words / 1.2) * RATE / STEP)           # slower than 1.2 words a second is a runaway
    why = ''
    for n in range(TRIES):
        used = (int(seed) + 1000 * n) % 2 ** 32
        mx.random.seed(used)
        got = next(iter(M.generate(text, instruct=direction or None, max_tokens=most, inference_timesteps=int(steps),
                                   cfg_value=float(cfg), **voice)))
        if got.sample_rate != RATE:
            raise NotVoxCPM2(f'The model answered at {got.sample_rate} Hz instead of {RATE}.')
        x = np.array(got.audio.astype(mx.float32)).reshape(-1)
        del got
        mx.clear_cache()
        if not len(x) or not np.isfinite(x).all():
            why = 'the sound was broken'
            continue
        if len(x) >= most * STEP:
            why = 'the reading did not come to an end'
            continue
        x = trim(x / max(1., float(np.abs(x).max())))
        if len(x) < RATE * words / 7 or np.abs(x).max() < .02:
            why = 'words were missing'
            continue
        LAST.update(seed=used, tries=n + 1)
        return x, RATE
    raise Unsteady(f'VoxCPM2 could not read this cleanly in {TRIES} tries ({why}): {text[:80]}')


def design(description, text, seed=7, steps=10, cfg=2.0):
    """A new voice, made only from a written description. Keep a good take with save() as the narrator's reference."""
    description = plain(description)
    if not description:
        raise Refused('Describe the voice first.')
    return read(plain(text), description, seed, steps, cfg)


def say(text, reference_wav, reference_text=None, style='', seed=7, steps=10, cfg=2.0):
    """The designed voice reads a line.
    With a style the reference gives the voice and the style gives the feeling. Without one, the model continues the
    reference reading itself (closest to the original voice). The two are never mixed: in that second way the model
    does not follow directions and could read them aloud."""
    made = card(reference_wav)
    style, ref = plain(style), str(reference_wav)
    if style:
        return read(plain(text), style, seed, steps, cfg, ref_audio=ref)
    before = plain(reference_text or made['text']) + ' '
    return read(plain(text), None, seed, steps, cfg, ref_audio=ref, prompt_audio=ref, prompt_text=before)


# ---- files and their cards --------------------------------------------------------------------------------------

def card(wav):
    """The card of a voice made here. Raises Refused for any other recording."""
    try:
        c = json.loads(Path(wav).with_suffix('.json').read_text(encoding='utf-8'))
        if c['engine'] == 'VoxCPM2' and c['sha256'] == digest(wav):
            return c
    except (OSError, ValueError, KeyError, TypeError):
        pass
    raise Refused(f'{Path(wav).name} has no matching voice card. Only voices designed here may be used, never a recording of a person.')


def save(x, out, **made):
    """Write the reading and its card. Both appear complete or not at all."""
    from scipy.io import wavfile
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(f'.{out.name}.part')
    wavfile.write(tmp, RATE, np.asarray(x, 'float32'))
    os.replace(tmp, out)
    c = dict(INFO, **made, **LAST, seconds=round(len(x) / RATE, 3), sha256=digest(out))
    tmp.write_text(json.dumps(c, indent=1, ensure_ascii=False), encoding='utf-8')
    os.replace(tmp, out.with_suffix('.json'))
    return c


# ---- worker -----------------------------------------------------------------------------------------------------

def handle(q):
    import mlx.core as mx
    t = time.time()
    mx.reset_peak_memory()
    how = {k: q[k] for k in ('seed', 'steps', 'cfg') if q.get(k) is not None}
    if q.get('do') == 'load':
        r = load(q['model'])
    elif q.get('do') == 'design':
        x, _ = design(q['description'], q['text'], **how)
        r = save(x, q['out'], made='design', description=plain(q['description']), text=plain(q['text']))
    elif q.get('do') == 'say':
        x, _ = say(q['text'], q['reference'], q.get('reference_text'), q.get('style', ''), **how)
        r = save(x, q['out'], made='say', voice=card(q['reference'])['sha256'], style=plain(q.get('style', '')), text=plain(q['text']))
    else:
        raise Refused(f'Unknown request: {q.get("do")}')
    return dict(r, took=round(time.time() - t, 2), gb=round(mx.get_peak_memory() / 1e9, 2))


def worker():
    out, sys.stdout = sys.stdout, sys.stderr                    # libraries may print, answers stay clean
    for line in sys.stdin:
        if not line.strip():
            continue
        q = {}
        try:
            q = json.loads(line)
            if q.get('do') == 'quit':
                break
            r = dict(ok=True, do=q.get('do'), out=q.get('out'), **handle(q))
        except Exception as e:                                  # the caller decides what to do, the worker stays up
            r = dict(ok=False, do=q.get('do') if isinstance(q, dict) else None, error=str(e) or repr(e), kind=type(e).__name__)
        print(json.dumps(r, ensure_ascii=False), file=out, flush=True)
        if r.get('kind') == 'NotVoxCPM2':
            return 2                                            # never go on with a different model
    return 0


def check(folder=None):
    """Everything that can be checked without the weights, plus the weights themselves when they are there."""
    from importlib.metadata import version
    from importlib.util import find_spec
    import mlx.core as mx
    r = dict(ok=True, python=sys.version.split()[0], **{n.replace('-', '_'): version(n) for n in ('mlx', 'mlx-audio', 'transformers', 'scipy')},
             chip=mx.device_info()['device_name'], port=find_spec('mlx_audio.tts.models.voxcpm2') is not None, weights='missing')
    r['ok'] = r['port']
    if folder and (Path(folder) / 'config.json').exists():
        try:
            r.update(identify(folder))
        except NotVoxCPM2 as e:
            r.update(ok=False, weights='refused', error=str(e))
    return r


if __name__ == '__main__':
    if sys.argv[1:2] == ['--check']:
        result = check(*sys.argv[2:3])
        print(json.dumps(result))
        sys.exit(not result['ok'])
    sys.exit(worker())
