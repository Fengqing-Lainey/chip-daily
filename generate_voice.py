"""Generate a voice sample from the existing CHIP demo narration in index.html."""
import asyncio
import pathlib
import re
import edge_tts

root = pathlib.Path(__file__).resolve().parent
page = (root / 'index.html').read_text(encoding='utf-8')
match = re.search(r'const text=`([^`]*)`;', page)
if not match:
    raise SystemExit('Narration not found: expected const text=`...`; in index.html')
text = match.group(1).strip()
if len(text) < 100:
    raise SystemExit('Narration unexpectedly short')
out = root / 'audio' / 'chip-yunjian-demo.mp3'
out.parent.mkdir(exist_ok=True)
async def main():
    voice = edge_tts.Communicate(text, voice='zh-CN-YunjianNeural', rate='-5%')
    await voice.save(str(out))
asyncio.run(main())
print(f'Created {out} ({out.stat().st_size} bytes)')
