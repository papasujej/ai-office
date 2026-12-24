"""Runs inside .venv-narrator, in its own process, so its memory is free again before anything is drawn.
Reads one JSON job from stdin: {model, ref, ref_text, reads:[{text, out, seed}]}. Prints one JSON line per finished reading. Works offline."""
import json,os,sys,time
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
def main():
    import numpy as np,mlx.core as mx
    from scipy.io import wavfile
    from mlx_audio.tts.utils import load_model
    j=json.load(sys.stdin);say=sys.stdout;sys.stdout=sys.stderr;m=load_model(j['model']);ref=j['ref']
    r,x=wavfile.read(ref);x=x.astype('float32')/(32768 if x.dtype.kind=='i' else 1);home=mx.array(x)
    def who(y):
        e=np.array(m.extract_speaker_embedding(y)).reshape(-1);return e/np.linalg.norm(e)
    me=who(home);mx.set_cache_limit(1<<30)
    for q in j['reads']:
        t=time.time();mx.random.seed(q.get('seed',7));a=np.concatenate([np.array(g.audio).reshape(-1) for g in m.generate(text=q['text'],ref_audio=ref,ref_text=j['ref_text'],lang_code='English',split_pattern='\n\n')]).astype('float32')
        wavfile.write(q['out'],24000,a);print(json.dumps(dict(out=q['out'],seconds=round(len(a)/24000,2),same=round(float(me@who(mx.array(a))),3),took=round(time.time()-t,1),gb=round(mx.get_peak_memory()/1e9,1))),file=say,flush=True);mx.clear_cache();mx.reset_peak_memory()
if __name__=='__main__':main()
