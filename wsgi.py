"""Public, read-only WSGI entry point for the free hosted dashboard."""
from web_dashboard import app


class ReadOnlyPublicControls:
    def __init__(self, wrapped_app):
        self.wrapped_app = wrapped_app

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "")
        method = environ.get("REQUEST_METHOD", "GET").upper()
        if path in {"/start", "/stop"} and method == "POST":
            body = b'{"error":"Remote bot controls are disabled on the public deployment."}'
            start_response(
                "403 Forbidden",
                [
                    ("Content-Type", "application/json"),
                    ("Content-Length", str(len(body))),
                    ("Cache-Control", "no-store"),
                ],
            )
            return [body]
        return self.wrapped_app(environ, start_response)


application = ReadOnlyPublicControls(app)
