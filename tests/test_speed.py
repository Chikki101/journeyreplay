import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

from journeyreplay.speed import measure_speed


@pytest.fixture
def server(tmp_path):
    (tmp_path / "file.bin").write_bytes(b"x" * 100_000)
    handler = partial(SimpleHTTPRequestHandler, directory=tmp_path)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()
    httpd.server_close()


def test_measures_a_download(server):
    assert measure_speed(f"{server}/file.bin") > 0


def test_missing_file_is_a_failure(server):
    assert measure_speed(f"{server}/missing.bin") is None