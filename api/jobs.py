import asyncio
import threading
from dataclasses import dataclass, field

from harness.runner import run as run_harness


@dataclass
class JobState:
    run_id: int | None = None
    status: str = "idle"
    current: str = ""
    completed: int = 0
    total: int = 0
    error: str = ""
    log: list[str] = field(default_factory=list)


_state = JobState()
_lock = threading.Lock()
_thread: threading.Thread | None = None


def get_state() -> JobState:
    with _lock:
        return JobState(
            run_id=_state.run_id,
            status=_state.status,
            current=_state.current,
            completed=_state.completed,
            total=_state.total,
            error=_state.error,
            log=list(_state.log),
        )


def _update(**kwargs):
    with _lock:
        for key, value in kwargs.items():
            setattr(_state, key, value)


def _append_log(line: str):
    with _lock:
        _state.log.append(line)


def is_running() -> bool:
    with _lock:
        return _state.status == "running"


def start(mode: str = "loop", max_attempts: int = 3, pause_s: int = 20) -> bool:
    """Kick off a run in a daemon thread. Returns False if one is already going."""
    global _thread

    if is_running():
        return False

    with _lock:
        _state.status = "running"
        _state.run_id = None
        _state.current = ""
        _state.completed = 0
        _state.total = 0
        _state.error = ""
        _state.log = []

    def worker():
        try:
            run_harness(
                mode=mode,
                max_attempts=max_attempts,
                pause_s=pause_s,
                on_event=_on_event,
            )
            _update(status="complete", current="")
        except Exception as e:
            _update(status="failed", error=str(e)[:500])

    _thread = threading.Thread(target=worker, daemon=True)
    _thread.start()
    return True


def _on_event(kind: str, **data):
    if kind == "run_started":
        _update(run_id=data["run_id"], total=data["total"])
        _append_log(f"run {data['run_id']} started ({data['total']} problems)")
    elif kind == "problem_started":
        _update(current=data["problem_id"])
    elif kind == "problem_done":
        with _lock:
            _state.completed += 1
        mark = "PASS" if data["solved"] else "FAIL"
        _append_log(f"{data['problem_id']}: {mark} in {data['attempts']} attempt(s)")
