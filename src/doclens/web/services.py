"""One lazy service per application, with a single active local-model request."""
from threading import Lock
from ..rag.generation.errors import GenerationError, RuntimeUnavailable


class ServiceBusy(GenerationError):
    code = "service_busy"
    http_status = 503


class AnswerServiceSlot:
    def __init__(self, factory, instance=None):
        self.factory, self.instance = factory, instance
        self.lock = Lock()

    def ask(self, question):
        if not self.lock.acquire(blocking=False):
            raise ServiceBusy("Another question is being processed; try again shortly")
        try:
            if self.instance is None:
                try:
                    self.instance = self.factory()
                except (OSError, ValueError, KeyError) as error:
                    raise RuntimeUnavailable("Local configuration or retrieval assets are unavailable") from error
            return self.instance.ask(question)
        finally:
            self.lock.release()
