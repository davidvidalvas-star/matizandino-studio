import json, pathlib, sys, subprocess, tempfile
from basic_pitch.inference import predict
from basic_pitch import ICASSP_2022_MODEL_PATH

source = pathlib.Path(sys.argv[1])
out = pathlib.Path("scores/basic-pitch")
out.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    wav = pathlib.Path(tmp) / "audio.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-i", str(source), "-vn", "-ac", "1", "-ar", "22050", str(wav)], check=True)
    _, midi, events = predict(str(wav), ICASSP_2022_MODEL_PATH)
    midi.write(str(out / "latest.mid"))
notes = sorted([{"startTimeSeconds":float(s), "durationSeconds":float(e-s), "pitchMidi":int(p), "amplitude":float(a)} for s,e,p,a,*_ in events if e>s], key=lambda x:x["startTimeSeconds"])
if not notes:
    raise RuntimeError("Basic Pitch no detectó notas")
(out / "latest-events.json").write_text(json.dumps(notes, indent=2))
(out / "latest-info.json").write_text(json.dumps({"source":source.name,"count":len(notes),"engine":"Spotify Basic Pitch","tempo_verified":False}, indent=2))
print(f"Detected {len(notes)} notes")
