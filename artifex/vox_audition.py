"""OCULUS VOX: offline CPU voice auditions, no user input or external TTS API."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from misaki.espeak import EspeakG2P

LINES={
    "fr": {
        "voice":"ff_siwis","language":"fr-fr",
        "texts":[
            "Canal ouvert. Je suis Oculus. Les archives de Lux Ferox sont à ta disposition. Épargne-moi le cérémonial. Quel dossier cherches-tu ?",
            "Aucune trace exploitable dans mon index. Je ne fabrique pas de réponses pour meubler le silence."
        ]
    },
    "en": {
        "voice":"af_heart","language":"en-us",
        "texts":[
            "Channel open. I'm Oculus. The Lux Ferox archives are at your disposal. Skip the ceremony. Which record are you looking for?",
            "No usable trace in my index. I won't fabricate an answer to fill the silence."
        ]
    }
}
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    models=Path(sys.argv[1])
    out=Path(sys.argv[2])
    out.mkdir(parents=True,exist_ok=True)
    model=models/"kokoro-v1.0.onnx"
    voices=models/"voices-v1.0.bin"
    engine=Kokoro(str(model),str(voices))
    records=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for lang,cfg in LINES.items():
            phonemize=EspeakG2P(language=cfg["language"])
            for i,line in enumerate(cfg["texts"]):
                phonemes,_=phonemize(line)
                samples,sr=engine.create(phonemes,cfg["voice"],is_phonemes=True,speed=.95)
                samples=np.asarray(samples,dtype=np.float32)
                assert samples.size>sr and np.isfinite(samples).all() and np.max(np.abs(samples))>.005
                wav=tmp/"original.wav"
                sf.write(wav,samples,sr)
                # Compare untreated neural speech with a restrained original character effect.
                for variant,filters in (
                    ("natural","highpass=f=65,alimiter=limit=0.92"),
                    ("synthetic","asetrate=22080,aresample=24000,highpass=f=65,equalizer=f=1800:t=q:w=1:g=-2,aecho=0.8:0.88:32:0.09,alimiter=limit=0.92")
                ):
                    target=out/f"{lang}-{i+1:02d}-{variant}.mp3"
                    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-af",filters,"-codec:a","libmp3lame","-b:a","96k",str(target)],check=True)
                    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(target)],text=True).strip())
                    assert 1<duration<90 and target.stat().st_size>1000
                    records.append({"file":target.name,"language":lang,"voice":cfg["voice"],"text":line,"variant":variant,"seconds":duration,"sha256":digest(target)})
    (out/"manifest.json").write_text(json.dumps({"model":"hexgrad/Kokoro-82M","model_release":"kokoro-onnx model-files-v1.0","model_sha256":digest(model),"voices_sha256":digest(voices),"records":records},ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"README.txt").write_text("OCULUS VOX auditions only. Kokoro-82M model: Apache 2.0; kokoro-onnx: MIT. French voice ff_siwis; source SIWIS French Speech Synthesis Database, University of Edinburgh (see https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md). Review voice quality and applicable source attribution before publication. No commercial TTS API used.\\n",encoding="utf-8")
    print(f"PASS: {len(records)} MP3 voice auditions; {sum(r['seconds'] for r in records):.1f} seconds.")
if __name__=="__main__":
    main()
