"""Word-level timings for the voiceover -> edit/words.json + edit/transcript.txt
   python edit/transcribe.py [audio/vo.mp3]   (local, offline after the first model download)"""
import os, sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

HERE = os.path.dirname(__file__)
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'audio', 'vo.mp3')
raw = os.path.join(HERE, '..', 'cache', 'vo16k.f32')
os.makedirs(os.path.dirname(raw), exist_ok=True)
# decode with ffmpeg ourselves: faster-whisper's bundled PyAV decode can break on newer av versions
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', raw])
audio = np.fromfile(raw, np.float32)
model = WhisperModel('small.en', device='cpu', compute_type='int8')
segs, _ = model.transcribe(audio, word_timestamps=True)
words, lines = [], []
for s in segs:
    lines.append('[%.2f-%.2f] %s' % (s.start, s.end, s.text.strip()))
    for w in s.words:
        words.append(dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)))
json.dump(words, open(os.path.join(HERE, 'words.json'), 'w'), indent=0)
open(os.path.join(HERE, 'transcript.txt'), 'w').write('\n'.join(lines))
print('\n'.join(lines))
print('\n%d words, %.2fs. Check names/homophones and add FIXES in shots.py (index -> corrected word).' % (len(words), len(audio) / 16000))
for i, w in enumerate(words):
    print(i, w['w'], w['s'], end=' | ')
