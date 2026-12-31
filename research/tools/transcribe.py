import sys, json, wave, time
import numpy as np
import mlx_whisper

src, out = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else "mlx-community/whisper-large-v3-turbo"
w = wave.open(src, "rb")
assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2
audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
w.close()
# "nodigits" as the 4th argument stops the model writing figures, so a spoken price comes out as words
suppress = "-1"
if len(sys.argv) > 4 and sys.argv[4] == "nodigits":
    from mlx_whisper.tokenizer import get_tokenizer
    tk = get_tokenizer(multilingual=True, num_languages=100, language="vi", task="transcribe")
    suppress = [-1] + [i for i in range(tk.eot) if any(ch.isdigit() for ch in tk.decode([i]))]
t0 = time.time()
res = mlx_whisper.transcribe(
    audio,
    path_or_hf_repo=model,
    language="vi",
    condition_on_previous_text=False,
    word_timestamps=True,
    verbose=False,
    suppress_tokens=suppress,
)
print("seconds of audio", round(len(audio) / 16000), "transcribed in", round(time.time() - t0), "s")
segs = [
    {"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip(),
     "no_speech": round(s.get("no_speech_prob", 0), 2), "avg_logprob": round(s.get("avg_logprob", 0), 2),
     "words": [{"w": w["word"].strip(), "s": round(float(w["start"]), 2), "e": round(float(w["end"]), 2), "p": round(float(w.get("probability", 0)), 3)} for w in s.get("words", [])]}
    for s in res["segments"]
]
json.dump({"model": model, "segments": segs}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("segments", len(segs))
