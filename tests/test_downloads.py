import hashlib
import io
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
import hub_downloads as downloads


class Response(io.BytesIO):
    def __init__(self, data, status=200, headers=None):
        super().__init__(data)
        self.status, self.headers = status, headers or {}


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name) / 'App.exe'
        self.payload = b'verified bytes' * 30000
        self.sha = hashlib.sha256(self.payload).hexdigest()
        self.url = 'https://github.com/d4rv1n17/test/releases/download/v1/App.exe'
        self.control = downloads.DownloadControl()

    def run_download(self, opener, interrupted=lambda: False, report=lambda *args: None):
        return downloads.download(self.url, self.target, self.sha, len(self.payload), opener,
                                  self.control, interrupted, report, '1.8.0')

    def seed_partial(self, count):
        self.target.with_suffix('.part').write_bytes(self.payload[:count])
        self.target.with_suffix('.part.json').write_text(json.dumps(dict(url=self.url, sha256=self.sha, size=len(self.payload))))

    def test_resume_uses_range_and_verifies_whole_result(self):
        self.seed_partial(70000)
        def open_(request, **kwargs):
            self.assertEqual(request.get_header('Range'), 'bytes=70000-')
            return Response(self.payload[70000:], 206, {'Content-Range': f'bytes 70000-{len(self.payload)-1}/{len(self.payload)}'})
        self.run_download(open_)
        self.assertEqual(self.target.read_bytes(), self.payload)
        self.assertFalse(self.target.with_suffix('.part').exists())
        self.assertFalse(self.target.with_suffix('.part.json').exists())

    def test_ignored_range_restarts_instead_of_appending_duplicate_bytes(self):
        self.seed_partial(70000)
        self.run_download(lambda *args, **kwargs: Response(self.payload))
        self.assertEqual(self.target.read_bytes(), self.payload)

    def test_network_failure_retains_progress_and_next_attempt_resumes(self):
        with self.assertRaises(OSError):
            self.run_download(lambda *args, **kwargs: Response(self.payload[:100000]))
        self.assertEqual(self.target.with_suffix('.part').stat().st_size, 100000)
        self.assertFalse(self.target.exists())
        self.run_download(lambda *args, **kwargs: Response(self.payload[100000:], 206,
            {'Content-Range': f'bytes 100000-{len(self.payload)-1}/{len(self.payload)}'}))
        self.assertEqual(self.target.read_bytes(), self.payload)

    def test_pause_closes_response_then_resumes_with_correct_range(self):
        calls, paused, result = [], threading.Event(), []
        def report(received, *args):
            if not paused.is_set():
                self.control.set_paused(True)
                paused.set()
        def open_(request, **kwargs):
            offset = int(request.get_header('Range', 'bytes=0-').split('=')[1][:-1])
            calls.append(offset)
            return Response(self.payload[offset:], 206 if offset else 200,
                            {'Content-Range': f'bytes {offset}-{len(self.payload)-1}/{len(self.payload)}'})
        def transfer():
            try:
                self.run_download(open_, report=report)
                result.append('complete')
            except Exception as error:
                result.append(error)
        thread = threading.Thread(target=transfer)
        thread.start()
        self.assertTrue(paused.wait(3))
        time.sleep(.05)
        self.assertFalse(self.target.exists())
        self.control.set_paused(False)
        thread.join(4)
        self.assertFalse(thread.is_alive())
        self.assertEqual(result, ['complete'])
        self.assertGreater(calls[1], 0)
        self.assertEqual(self.target.read_bytes(), self.payload)

    def test_cancel_removes_partial_and_invalid_range_never_installs(self):
        self.seed_partial(80000)
        with self.assertRaises(downloads.DownloadCancelled):
            self.run_download(lambda *args, **kwargs: Response(self.payload), interrupted=lambda: True)
        self.assertEqual(list(self.target.parent.iterdir()), [])
        self.seed_partial(80000)
        with self.assertRaises(ValueError):
            self.run_download(lambda *args, **kwargs: Response(self.payload[80000:], 206, {'Content-Range': 'bytes 2-5/10'}))
        self.assertFalse(self.target.exists())
        self.assertFalse(self.target.with_suffix('.part').exists())

    def test_hash_failure_removes_corrupt_content_and_valid_cache_avoids_network(self):
        with self.assertRaises(ValueError):
            self.run_download(lambda *args, **kwargs: Response(b'x' * len(self.payload)))
        self.assertEqual(list(self.target.parent.iterdir()), [])
        self.target.write_bytes(self.payload)
        def forbidden(*args, **kwargs):
            self.fail('A verified cached asset should not be downloaded again')
        self.run_download(forbidden)
