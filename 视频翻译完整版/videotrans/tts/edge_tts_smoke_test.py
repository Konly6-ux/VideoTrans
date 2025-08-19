import os
import sys
import asyncio
import random
from pathlib import Path


def _clear_proxy():
    for key in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
        os.environ.pop(key, None)
    os.environ['NO_PROXY'] = '*'
    os.environ['no_proxy'] = '*'


async def _once(text: str, voice: str, out: Path):
    import edge_tts
    com = edge_tts.Communicate(text, voice)
    await com.save(str(out))


async def _probe_concurrency(voice: str) -> int:
    import edge_tts
    texts = ["probe one", "probe two", "probe three"]
    candidates = [13, 12, 10, 8, 6, 4, 3, 2, 1]

    async def one(idx: int, txt: str) -> bool:
        _clear_proxy()
        out = Path("edge_smoke_batch") / f"_probe_{idx}.mp3"
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            com = edge_tts.Communicate(txt, voice)
            await com.save(str(out))
            ok = out.exists() and out.stat().st_size > 200
            try:
                if out.exists():
                    out.unlink()
            except Exception:
                pass
            return ok
        except Exception:
            return False

    for c in candidates:
        sem = asyncio.Semaphore(c)
        async def run_task(i):
            async with sem:
                # small stagger
                if i:
                    await asyncio.sleep(0.05 * (i % c))
                return await one(i, texts[i])
        tasks = [asyncio.create_task(run_task(i)) for i in range(min(3, len(texts)))]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success = all(r is True for r in results)
        print(f"[PROBE] concurrency={c}: {'OK' if success else 'FAIL'}")
        if success:
            return c
    return 1


def main():
    _clear_proxy()
    try:
        import edge_tts  # noqa
    except Exception as e:
        print(f"[FAIL] 无法导入 edge_tts: {e}")
        sys.exit(1)

    base_text = "Hello from Edge TTS"
    mode = sys.argv[1] if len(sys.argv) > 1 else "smoke"
    voice = sys.argv[2] if len(sys.argv) > 2 else "en-US-AriaNeural"
    out_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("edge_smoke_batch")
    out_dir.mkdir(parents=True, exist_ok=True)

    if mode.lower() == "probe":
        c = asyncio.run(_probe_concurrency(voice))
        print(f"[SUMMARY] best_concurrency={c}")
        sys.exit(0 if c >= 1 else 4)

    ok = 0
    fail = 0
    total = 10
    max_tries = 6
    base_delay = 1.2
    max_delay = 15

    for i in range(total):
        _clear_proxy()
        out = out_dir / f"sample_{i+1:02d}.mp3"
        text = f"{base_text} {i+1}"

        success = False
        last_err = None
        for attempt in range(1, max_tries + 1):
            try:
                asyncio.run(_once(text, voice, out))
                if out.exists() and out.stat().st_size > 200:
                    ok += 1
                    success = True
                    print(f"[OK] {out}")
                    break
                else:
                    last_err = RuntimeError("空文件")
                    raise last_err
            except Exception as e:
                last_err = e
                delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
                delay = delay * (0.75 + random.random() * 0.5)
                print(f"[RETRY] 第{i+1}条 第{attempt}次失败，将在{delay:.2f}s后重试: {e}")
                asyncio.run(asyncio.sleep(delay))
                _clear_proxy()
                continue

        if not success:
            fail += 1
            print(f"[FAIL] 第{i+1}条最终失败: {last_err}")

    print(f"[SUMMARY] ok={ok}, fail={fail}, total={total}")
    sys.exit(0 if ok == total and fail == 0 else 4)


if __name__ == "__main__":
    main()


