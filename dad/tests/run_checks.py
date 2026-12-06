#!/usr/bin/env python3
"""Run Dad's click-through checks with an isolated browser and optional local server."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from urllib.parse import urlsplit

REPO = Path(__file__).resolve().parents[2]
LIVE_URL = 'https://clai1200la.github.io/Bangtao-Conditioning/dad/'


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


@contextmanager
def local_app():
    # The OS selects an unused port; avoid ports reserved by the Cloud desktop.
    reserved = {22, 8000, 8001, 8080, 8081, 8082, 8083, 8085, 9222, 31460, 50002}
    while True:
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(REPO)))
        if server.server_port not in reserved:
            break
        server.server_close()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}/dad/'
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def execute(url, args, artifacts):
    env = dict(os.environ, DAD_TEST_URL=url, DAD_TEST_ARTIFACTS=str(artifacts),
               DAD_TEST_BROWSER=args.browser, DAD_TEST_HEADED=str(int(args.headed)),
               DAD_TEST_IGNORE_HTTPS_ERRORS=str(int(args.ignore_https_errors)), PYTHONUNBUFFERED='1')
    print(f'Testing {url}\nBrowser: {args.browser}\nEvidence: {artifacts}', flush=True)
    print('Uses disposable browser profiles and synthetic records; no existing browser data is read.', flush=True)
    with (artifacts / 'run.log').open('w') as log:
        process = subprocess.Popen([sys.executable, str(REPO / 'dad/tests/check_app.py')],
                                   cwd=REPO, env=env, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True)
        try:
            for line in process.stdout:
                print(line, end='', flush=True)
                log.write(line)
                log.flush()
            code = process.wait()
        except KeyboardInterrupt:
            process.terminate()
            process.wait()
            code = 130
    result_path = artifacts / 'results.json'
    result = json.loads(result_path.read_text()) if result_path.exists() else {
        'status': 'failed', 'cases': [], 'error': 'Browser setup or test import failed; see run.log.'}
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=REPO, capture_output=True, text=True)
    result.update(url=url, exit_code=code, source_commit=commit.stdout.strip(),
                  browser=args.browser, https_errors_ignored=args.ignore_https_errors,
                  isolated_profiles=True, browser_control='Playwright scripted checks',
                  browser_fallback='Browser extension control tool unavailable; repeatable scripts requested.')
    if code != 0:
        result['status'] = 'failed'
    result_path.write_text(json.dumps(result, indent=2) + '\n')
    passed = sum(c['status'] == 'passed' for c in result['cases'])
    print(f"\n{result['status'].upper()}: {passed}/{len(result['cases'])} scenarios passed. Report: {result_path}")
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group()
    target.add_argument('--live', action='store_true', help='Test the deployed GitHub Pages app.')
    target.add_argument('--url', help='Test an existing app URL ending in /dad/.')
    parser.add_argument('--browser', choices=['chromium', 'webkit', 'firefox'], default='chromium')
    parser.add_argument('--headed', action='store_true', help='Show the separate test browser.')
    parser.add_argument('--artifacts', type=Path, help='Save reports/screenshots here; default is a new /tmp folder.')
    parser.add_argument('--ignore-https-errors', action='store_true',
                        help='Only for a test proxy with an untrusted certificate; off by default.')
    args = parser.parse_args()
    if importlib.util.find_spec('playwright') is None:
        parser.exit(2, 'Install test dependencies: python3 -m pip install playwright\n'
                       'Then install a browser: python3 -m playwright install chromium\n')
    url = LIVE_URL if args.live else args.url
    if url:
        parsed = urlsplit(url)
        if parsed.scheme not in ['http', 'https'] or not parsed.netloc or not parsed.path.endswith('/dad/') or parsed.query or parsed.fragment:
            parser.error('--url must be an HTTP(S) app base URL ending in /dad/, without a query or #route.')
    artifacts = args.artifacts.expanduser().resolve() if args.artifacts else Path(tempfile.mkdtemp(prefix='dad-clickthrough-'))
    artifacts.mkdir(parents=True, exist_ok=True)
    if any(artifacts.iterdir()):
        parser.error('Choose an empty artifacts folder so existing files are not overwritten.')
    if url:
        return execute(url, args, artifacts)
    with local_app() as url:
        return execute(url, args, artifacts)


if __name__ == '__main__':
    sys.exit(main())
