# Gera a narracao em ingles (voz Will) a partir de jobs.json. Chave em ~/.el_key (nunca no repositorio).
import json, os, sys, time, urllib.request
VOICE = "CstacWqMhJQlnfLPxRG4"
key = open(os.path.expanduser("~/.el_key")).read().strip()
here = os.path.dirname(os.path.abspath(__file__))
for j in json.load(open(os.path.join(here, "jobs.json"), encoding="utf-8")):
    out = os.path.join(here, j["dir"], j["file"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out) and os.path.getsize(out) > 8000:
        continue
    body = {"text": j["text"], "model_id": "eleven_multilingual_v2", "language_code": "en",
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True}}
    if j["prev"]: body["previous_text"] = j["prev"]
    if j["next"]: body["next_text"] = j["next"]
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    for t in range(3):
        try:
            open(out, "wb").write(urllib.request.urlopen(req, timeout=60).read()); break
        except Exception as e:
            print("retry", out, e); time.sleep(3)
    print(out, os.path.getsize(out))
