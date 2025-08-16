import os
import asyncio
from edge_tts import Communicate

# 清理可能的代理环境变量，避免影响直连
for k in ("HTTP_PROXY","HTTPS_PROXY","http_proxy","https_proxy","ALL_PROXY","all_proxy","NO_PROXY","no_proxy"):
    os.environ.pop(k, None)

async def main():
    try:
        tts = Communicate("これはテストです。", voice="ja-JP-NanamiNeural", rate="+0%", volume="+0%", pitch="+0Hz")
        os.makedirs("test_output", exist_ok=True)
        await tts.save("test_output/test_edge_tts_smoke.wav")
        print("EDGE_TTS_SMOKE_OK")
    except Exception as e:
        print("EDGE_TTS_SMOKE_FAIL:", repr(e))

if __name__ == "__main__":
    asyncio.run(main()) 