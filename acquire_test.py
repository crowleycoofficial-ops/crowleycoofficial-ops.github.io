import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch
import acquire

class AcquisitionTest(unittest.TestCase):
    def test_bad_url_and_path(self):
        for id,url in [("../escape","https://www.aaro.mil/a.pdf"),("ok","https://evil.test/a.pdf"),("ok","http://www.aaro.mil/a.pdf")]:
            with self.assertRaises(ValueError):
                acquire.validate(dict(id=id,title="Example",url=url))

    def test_partial_batch_keeps_successes(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            queue=root/"queue.json"
            queue.write_text(json.dumps({"documents":[{"id":"a"},{"id":"b"},{"id":"c"}]}))
            def fake(entry,out):
                status="failed" if entry["id"]=="b" else "acquired"
                return {"id":entry["id"],"status":status}
            with patch.object(acquire,"acquire",side_effect=fake):
                self.assertEqual(acquire.run(queue,root/"out"),0)
            report=json.loads((root/"out/report.json").read_text())
            self.assertEqual(report["counts"],{"acquired":2,"already-acquired":0,"failed":1})
            self.assertEqual(report["published"],0)

    def test_all_failed(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            queue=root/"queue.json"
            queue.write_text(json.dumps({"documents":[{"id":"a"}]}))
            with patch.object(acquire,"acquire",return_value={"id":"a","status":"failed"}):
                self.assertEqual(acquire.run(queue,root/"out"),1)

    def test_retry_optional_failures_is_green(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            queue=root/"queue.json"
            queue.write_text(json.dumps({"documents":[{"id":"a"},{"id":"b","allow_failure":True}]}))
            with patch.object(acquire,"acquire",side_effect=[{"status":"already-acquired"},{"status":"failed"}]):
                self.assertEqual(acquire.run(queue,root/"out"),0)

    def test_retry_required_failure_is_red(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            queue=root/"queue.json"
            queue.write_text(json.dumps({"documents":[{"id":"a"},{"id":"b"}]}))
            with patch.object(acquire,"acquire",side_effect=[{"status":"already-acquired"},{"status":"failed"}]):
                self.assertEqual(acquire.run(queue,root/"out"),1)
