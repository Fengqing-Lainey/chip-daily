"""Generate CHIP MP3 from the latest approved narration text."""
import asyncio
from pathlib import Path
import edge_tts

root = Path(__file__).resolve().parent
script = (root / 'narration.txt').read_text(encoding='utf-8').strip()
if len(script) < 100:
    raise ValueError('narration.txt is empty or too short')
async def main():
    output = root / 'audio' / 'latest.mp3'
    output.parent.mkdir(exist_ok=True)
    await edge_tts.Communicate(script, voice='zh-CN-YunjianNeural', rate='-5%').save(str(output))
    print('Generated', output, output.stat().st_size)
asyncio.run(main())
