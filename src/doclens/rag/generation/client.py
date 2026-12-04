"""Ollama adapter with local identity, memory, and raw-context checks."""
from copy import deepcopy
import ctypes
from .context import fits_context, prompt_token_upper_bound, render_qwen_prompt
from .errors import ContextBudgetError, InvalidModelOutput, ResourceNotReady, RuntimeUnavailable
from .transport import LocalHTTP


def available_memory_gib():
    class Status(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong),
                    *[(name, ctypes.c_ulonglong) for name in ("total", "available", "page_total", "page_available", "virtual_total", "virtual_available", "extended")]]
    status = Status()
    status.size = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise ResourceNotReady("Could not measure available memory")
    return status.available / 2**30


class OllamaClient:
    def __init__(self, config, transport=None, memory_probe=None):
        self.config = deepcopy(config)
        self.transport = transport if transport is not None else LocalHTTP(config["base_url"], config["timeout_seconds"])
        self.memory_probe = memory_probe if memory_probe is not None else available_memory_gib
        self.last_metrics = {}

    def check_identity(self):
        expected_version = self.config.get("installed_runtime_version")
        expected_digest = self.config.get("installed_model_digest")
        if not expected_version or not expected_digest:
            raise RuntimeUnavailable("Runtime and model identity have not been recorded")
        if self.transport.request("/api/version").get("version") != expected_version:
            raise RuntimeUnavailable("Local runtime version changed")
        models = self.transport.request("/api/tags").get("models", [])
        model = next((m for m in models if m.get("name") == self.config["model"]), None)
        if model is None or model.get("digest") != expected_digest:
            raise RuntimeUnavailable("Selected model is missing or its digest changed")
        return model

    def generate(self, *, messages, schema):
        self.last_metrics = {}
        if not self.config["model"].startswith("qwen3:"):
            raise RuntimeUnavailable("Raw adapter requires the recorded Qwen3 model family")
        options = self.config["options"]
        if not fits_context(messages, options["num_ctx"], options["num_predict"]):
            raise ContextBudgetError("Prompt exceeds the conservative model context budget")
        self.check_identity()
        if self.memory_probe() < self.config["memory_readiness_target_available_gib"]:
            raise ResourceNotReady("Free more RAM before loading the model; the configured readiness target is not met")
        response = self.transport.request("/api/generate", {
            "model": self.config["model"], "prompt": render_qwen_prompt(messages), "raw": True,
            "format": schema, "stream": False, "think": False,
            "keep_alive": self.config["keep_alive"], "options": options,
        })
        if response.get("done") is not True or response.get("done_reason") != "stop":
            raise InvalidModelOutput("Generation did not finish normally; truncated output is not an answer")
        count = response.get("prompt_eval_count")
        if type(count) is not int or count < 1 or count > prompt_token_upper_bound(messages):
            raise InvalidModelOutput("Runtime token count conflicts with the bounded raw prompt")
        output_count = response.get("eval_count")
        if type(output_count) is not int or not 0 < output_count <= options["num_predict"]:
            raise InvalidModelOutput("Unexpected output token count")
        content = response.get("response")
        if not isinstance(content, str) or not content.strip() or response.get("thinking"):
            raise InvalidModelOutput("Missing final answer or unexpected thinking output")
        self.last_metrics = {key: response.get(key) for key in (
            "prompt_eval_count", "eval_count", "total_duration", "load_duration", "eval_duration")}
        return content
