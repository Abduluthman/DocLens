"""Operational failures are distinct from insufficient evidence."""
class GenerationError(RuntimeError):
    code = "generation_error"
    http_status = 502

class RuntimeUnavailable(GenerationError):
    code = "runtime_unavailable"
    http_status = 503

class GenerationTimeout(GenerationError):
    code = "generation_timeout"
    http_status = 504

class InvalidModelOutput(GenerationError):
    code = "invalid_model_output"

class ResourceNotReady(GenerationError):
    code = "insufficient_memory"
    http_status = 503

class ContextBudgetError(GenerationError):
    code = "context_budget_exceeded"
    http_status = 413
