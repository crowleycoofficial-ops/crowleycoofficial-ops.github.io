"""Generate all original NPC reply lines in ABYSS SIREN, on CPU."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
from scipy.signal import butter,sosfilt
import soundfile as sf
from kokoro_onnx import Kokoro
from misaki.espeak import EspeakG2P

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def pitch(wav,factor):
    return np.frombuffer(subprocess.check_output([
        "ffmpeg","-v","error","-i",str(wav),"-af",
        f"rubberband=pitch={factor}:tempo=0.89:formant=shifted:pitchq=quality",
        "-ar","24000","-ac","1","-f","f32le","-"]),dtype=np.float32)

def main():
    models,out=map(Path,sys.argv[1:3])
    out.mkdir(parents=True,exist_ok=True)
    model=models/"kokoro-v1.0.onnx"
    voices=models/"voices-v1.0.bin"
    bank=json.loads(subprocess.check_output(["node","-e","console.log(JSON.stringify(require('./oculus-guide.js').voiceBank()))"],text=True))
    engine=Kokoro(str(model),str(voices))
    records=[]
    configs={"fr":("ff_siwis","fr-fr"),"en":("af_heart","en-us")}
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/"source.wav"
        for lang,(voice,locale) in configs.items():
            g2p=EspeakG2P(language=locale)
            for kind,lines in bank[lang].items():
                assert kind.isalpha()
                for i,text in enumerate(lines):
                    # Say 42 correctly rather than relying on phoneme normalization.
                    speech=text.replace("42.","Quarante-deux." if lang=="fr" else "Forty-two.")
                    phonemes,_=g2p(speech)
                    samples,sr=engine.create(phonemes,voice,is_phonemes=True,speed=.95)
                    assert np.isfinite(samples).all() and len(samples)>0
                    sf.write(wav,samples,sr)
                    x=pitch(wav,.91);sub=pitch(wav,.60)
                    sub=np.pad(sub,(0,max(0,len(x)-len(sub))))[:len(x)]
                    t=np.arange(len(x))/24000
                    y=x*(.65+.35*np.sin(2*np.pi*92*t))+.14*sub
                    delay=round(.022*24000);y[delay:]+=.13*x[:-delay]
                    y=sosfilt(butter(2,[100,6400],btype="bandpass",fs=24000,output="sos"),y)
                    y=np.tanh(y*2);y=y*.89/max(.01,np.max(np.abs(y)))
                    assert np.isfinite(y).all() and np.max(np.abs(y))>.005
                    target=out/f"{lang}-{kind}-{i+1:02d}.mp3"
                    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","24000","-ac","1","-i","-","-c:a","libmp3lame","-b:a","112k",str(target)],input=y.astype("<f4").tobytes(),check=True)
                    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(target)],text=True))
                    assert .4<duration<90 and target.stat().st_size>1000
                    records.append({"file":target.name,"lang":lang,"kind":kind,"index":i,"text":text,"seconds":duration,"sha256":digest(target)})
    assert len(records)==sum(len(pool) for lang in bank.values() for pool in lang.values())
    (out/"manifest.json").write_text(json.dumps({"voice":"ABYSS SIREN","model":"hexgrad/Kokoro-82M","model_sha256":digest(model),"voices_sha256":digest(voices),"records":records},ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"README.txt").write_text("Kokoro-82M: Apache 2.0; kokoro-onnx: MIT. Voices ff_siwis and af_heart. Source information: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md . French training data: The SIWIS French Speech Synthesis Database (2017), Junichi Yamagishi, Pierre-Edouard Honnet, Philip Garner and Alexandros Lazaridis, University of Edinburgh; https://datashare.ed.ac.uk/handle/10283/2353 ; CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . The speech was synthesized and electronically processed for the fictional OCULUS character.\n",encoding="utf-8")
    print(f"PASS: {len(records)} SIREN clips; {sum(r['seconds'] for r in records):.1f} seconds.")
if __name__=="__main__":
    main()
