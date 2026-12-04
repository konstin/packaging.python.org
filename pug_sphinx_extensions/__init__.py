from pathlib import PurePosixPath
from posixpath import normpath
from urllib.parse import urlsplit

from sphinx.application import Sphinx

SCHEMA_DIR = PurePosixPath("specifications/schemas")
LATEST_PREFIX = "/en/latest/"


def rewrite_schema_uri(app: Sphinx, uri: str) -> str | None:
    """Check published JSON schema links against the local files."""
    url = urlsplit(uri)
    if url.hostname == "packaging.python.org" and url.path.startswith(LATEST_PREFIX):
        path = PurePosixPath(url.path.removeprefix(LATEST_PREFIX))
    elif not url.scheme and not url.netloc and url.path:
        path = PurePosixPath(app.env.docname).parent / url.path
    else:
        return None

    path = PurePosixPath(normpath(path))
    if path.parent != SCHEMA_DIR or path.suffix != ".json":
        return None

    candidates = [app.confdir / entry / path for entry in app.config.html_extra_path]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate.resolve())
    # Give linkcheck a local path so it reports a missing schema as broken.
    if candidates:
        return str(candidates[0].resolve())
    return None


def setup(app: Sphinx) -> dict[str, bool]:
    app.connect("linkcheck-process-uri", rewrite_schema_uri)

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
