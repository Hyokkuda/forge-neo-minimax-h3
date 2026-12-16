"""Report long gaps without touching CUDA from the monitoring thread."""
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path


_latest = None


def snapshot():
    state = _latest
    if state is None:
        return "Waiting for H3"
    started, last, message = state
    now = time.monotonic()
    return f"{message} | {now-started:.0f}s elapsed | updated {now-last:.0f}s ago"


@contextmanager
def monitor(interval=60):
    owner = threading.get_ident()
    stop = threading.Event()
    started = last = time.monotonic()

    def mark(message):
        global _latest
        nonlocal last
        last = time.monotonic()
        from .meter import meter
        meter.mark(message)
        _latest = started, last, message
        print(f"[MiniMax H3] +{last-started:.1f}s {message}", flush=True)

    def poll():
        while not stop.wait(min(5, interval)):
            elapsed = time.monotonic() - last
            if elapsed < interval:
                continue
            frame = sys._current_frames().get(owner)
            stack = []
            while frame and len(stack) < 8:
                stack.append(f'{Path(frame.f_code.co_filename).name}:{frame.f_lineno} {frame.f_code.co_name}')
                frame = frame.f_back
            del frame
            print(f'[MiniMax H3] {elapsed:.0f}s since progress | ' + ' <- '.join(stack), flush=True)
            if stop.wait(interval * .9):
                return

    thread = threading.Thread(target=poll, daemon=True, name='H3 monitor')
    thread.start()
    try:
        yield mark
    finally:
        stop.set()
        thread.join(timeout=1)
