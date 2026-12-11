#!/usr/bin/env python3
"""Reproducible local demo; fake credential, local fixture, no production API."""
import json
import threading
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from api_check import check
from test_api_check import Handler


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:" + str(server.server_port) + "/v1"
    try:
        with patch.dict("os.environ", {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}):
            reports = [check(base, "FIXTURE-SECRET", "fixture-model", mode)
                       for mode in ("models", "chat", "stream")]
        print(json.dumps({"environment": "OFFLINE_SIMULATION", "production_check": False,
                          "external_api_calls": 0, "reports": reports}, indent=2))
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == "__main__":
    main()
