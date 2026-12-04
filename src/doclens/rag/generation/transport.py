"""Bounded, proxy-free, non-redirecting loopback HTTP transport."""
import json
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from .errors import GenerationTimeout, InvalidModelOutput, RuntimeUnavailable


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeUnavailable("Local runtime redirect refused")


class LocalHTTP:
    def __init__(self, base_url, timeout=180):
        url = urlsplit(base_url)
        if url.scheme != "http" or url.hostname not in ("localhost", "127.0.0.1", "::1") or url.username or url.password or url.path not in ("", "/") or url.query or url.fragment:
            raise ValueError("Generation runtime must be a loopback HTTP origin")
        if url.port is None:
            raise ValueError("Generation runtime origin requires an explicit port")
        self.base_url, self.timeout = base_url.rstrip("/"), timeout
        self.opener = build_opener(ProxyHandler({}), NoRedirect())

    def request(self, path, payload=None):
        if path not in ("/api/version", "/api/tags", "/api/show", "/api/generate", "/api/ps"):
            raise ValueError("Unsupported local endpoint")
        body = json.dumps(payload).encode() if payload is not None else None
        request = Request(self.base_url + path, data=body, headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                data = response.read(262145)
        except (TimeoutError, socket.timeout) as error:
            raise GenerationTimeout("Local generation timed out") from error
        except HTTPError as error:
            raise RuntimeUnavailable(f"Local runtime returned HTTP {error.code}") from error
        except URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                raise GenerationTimeout("Local generation timed out") from error
            raise RuntimeUnavailable("Local runtime is not reachable") from error
        if len(data) > 262144:
            raise InvalidModelOutput("Runtime response exceeded the size limit")
        try:
            result = json.loads(data)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise InvalidModelOutput("Runtime returned invalid JSON") from error
        if not isinstance(result, dict) or "error" in result:
            raise InvalidModelOutput("Runtime returned an unexpected response")
        return result
