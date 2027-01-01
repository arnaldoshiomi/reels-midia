import sys, os, json, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import render
from reels_def import REELS

rid = sys.argv[1]
audio_dir = sys.argv[2] if len(sys.argv) > 2 else None
jobs = [j for j in json.load(open('/home/claude/reels-midia/producao/audio_en/jobs.json')) if j['dir'] == rid]
scenes = [dict(s) for s in REELS[rid]]
clips = []
for i, s in enumerate(scenes):
    a = None
    if audio_dir:
        mp3 = os.path.join(audio_dir, f'raw_s{i+1}.mp3')
        wav = f'/tmp/{rid}_s{i+1}.wav'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', '48000', wav], check=True)
        a, sr = sf.read(wav)
        thr = 0.01 * np.abs(a).max()
        idx = np.where(np.abs(a) > thr)[0]
        a = a[idx[0]:idx[-1] + 1]
        speech = len(a) / 48000
    else:
        speech = len(jobs[i]['text'].split()) / 2.6
    s['dur'] = max(3.6, 0.35 + speech + 0.5) + (1.2 if i == len(scenes) - 1 else 0)
    clips.append(a)
out_v = f'/home/claude/work/{rid}_v.mp4'
total = render({'scenes': scenes}, out_v)
print(rid, 'dur', round(total, 2), [round(s['dur'], 2) for s in scenes])
if audio_dir:
    mix = np.zeros(int(total * 48000) + 48000)
    t = 0.0
    for s, a in zip(scenes, clips):
        st = int((t + 0.35) * 48000); mix[st:st + len(a)] += a; t += s['dur']
    sf.write(f'/tmp/{rid}_mix.wav', mix[:int(total * 48000)], 48000)
    flt = 'highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', out_v, '-i', f'/tmp/{rid}_mix.wav', '-af', flt,
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                    f'/home/claude/work/{rid}.mp4'], check=True)
    print('ok', f'/home/claude/work/{rid}.mp4')
