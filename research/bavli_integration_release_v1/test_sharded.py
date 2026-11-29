import json
from pathlib import Path
import tempfile
import unittest

import assemble_sharded as a


class ShardTests(unittest.TestCase):
    def test_unicode_record_boundaries_and_reconstruction(self):
        raw = b''.join(a.base.r.encoded({'id': i, 'quote': 'אמר רב'}) for i in range(7))
        chunks = a.split_stream(raw, 100)
        self.assertEqual(b''.join(chunks), raw)
        self.assertTrue(all(len(c) <= 100 for c in chunks))
        self.assertEqual([json.loads(line)['id'] for c in chunks for line in c.splitlines()], list(range(7)))
        with self.assertRaises(ValueError):
            a.split_stream(raw, 1)

    def test_publish_reproducible_and_corruption_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); stage = root / 'stage'; stage.mkdir()
            raw = b'{"id":1}\n{"id":2}\n{"id":3}\n'
            (stage / 'rows.jsonl').write_bytes(raw)
            manifest = dict(assembly_code_sha256='base-pin', files=[dict(path='rows.jsonl',
                bytes=len(raw), sha256=a.base.r.sha(raw))])
            (stage / 'OUTPUT_MANIFEST.json').write_bytes(a.base.r.encoded(manifest))
            first = a.publish(stage, root / 'one', 18)
            self.assertEqual(first, a.publish(stage, root / 'two', 18))
            index = a.base.r.read(root / 'one' / 'JSONL_STREAMS.json')['streams'][0]
            self.assertEqual(b''.join((root / 'one' / p['path']).read_bytes() for p in index['parts']), raw)
            (stage / 'rows.jsonl').write_bytes(b'bad')
            with self.assertRaises(ValueError):
                a.publish(stage, root / 'three', 18)


if __name__ == '__main__':
    unittest.main()
