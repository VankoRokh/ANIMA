"""Bounded dispatcher: workers не знают о Tk; close не ждёт задачи."""
from dataclasses import dataclass
import queue
import threading
import traceback


@dataclass(frozen=True)
class Result:
    operation_id: int
    key: str
    revision: int
    state: str
    value: object = None
    error: str | None = None
    details: str | None = None


class Dispatcher:
    def __init__(self, workers=2, capacity=4):
        if not 1 <= workers <= 2 or capacity < workers or capacity > 32:
            raise ValueError('Допустимо 1–2 workers и capacity workers–32.')
        self._tasks = queue.Queue(maxsize=capacity)
        self._results = queue.Queue(maxsize=capacity)
        self._capacity = capacity
        self._pending = {}
        self._counter = 0
        self._closed = threading.Event()
        self._threads = [threading.Thread(target=self._work, daemon=True,
                                         name=f'dev-console-{i}') for i in range(workers)]
        for thread in self._threads:
            thread.start()

    def submit(self, key, revision, function):
        """Вызывает только UI thread. None означает busy/closed, не автоматический retry."""
        token = (key, revision)
        if self._closed.is_set() or token in self._pending.values() or len(self._pending) >= self._capacity:
            return None
        self._counter += 1
        operation = self._counter
        self._pending[operation] = token
        self._tasks.put_nowait((operation, key, revision, function))
        return operation

    def _work(self):
        while not self._closed.is_set():
            try:
                operation, key, revision, function = self._tasks.get(timeout=0.1)
            except queue.Empty:
                continue
            if self._closed.is_set():
                return
            try:
                result = Result(operation, key, revision, 'SUCCEEDED', value=function())
            except Exception as exc:
                result = Result(operation, key, revision, 'FAILED', error=str(exc), details=traceback.format_exc())
            if not self._closed.is_set():
                self._results.put_nowait(result)  # outstanding <= capacity, включая результаты
            self._tasks.task_done()

    def drain(self, revision):
        results = []
        while True:
            try:
                result = self._results.get_nowait()
            except queue.Empty:
                break
            self._pending.pop(result.operation_id, None)
            if result.revision == revision and not self._closed.is_set():
                results.append(result)
        return results

    @property
    def pending(self):
        return len(self._pending)

    def close(self):
        self._closed.set()
        self._pending.clear()
