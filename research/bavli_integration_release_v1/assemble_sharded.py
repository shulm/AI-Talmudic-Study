"""Publish bounded JSONL files while preserving exact logical-stream hashes."""
import argparse
import json
from pathlib import Path
import tempfile

import assemble as base


def split_stream(raw, limit):
    """Keep complete UTF-8 JSONL records and their original order/bytes."""
    base.require(limit > 0, 'Shard limit must be positive')
    chunks, current = [], bytearray()
    for line in raw.splitlines(keepends=True):
        base.require(len(line) <= limit, 'Single JSONL record exceeds shard limit')
        if current and len(current) + len(line) > limit:
            chunks.append(bytes(current))
            current.clear()
        current.extend(line)
    if current:
        chunks.append(bytes(current))
    return chunks


def publish(staging, output, limit):
    staging, output = Path(staging).resolve(), Path(output).resolve()
    base.require(limit > 0, 'Shard limit must be positive')
    base.require(not output.is_relative_to(staging) and not staging.is_relative_to(output),
                 'Staging and output must be disjoint')
    manifest = base.r.read(staging / 'OUTPUT_MANIFEST.json')
    generated, streams = {}, []
    for entry in manifest['files']:
        raw = base.safe(staging, entry['path']).read_bytes()
        base.require(len(raw) == entry['bytes'] and base.r.sha(raw) == entry['sha256'],
                     'Staging hash mismatch: ' + entry['path'])
        if entry['path'].endswith('.jsonl') and len(raw) > limit:
            parts = []
            for i, chunk in enumerate(split_stream(raw, limit)):
                name = entry['path'][:-6] + '.parts/' + f'{i:05d}.jsonl'
                generated[name] = chunk
                parts.append(dict(path=name, bytes=len(chunk), sha256=base.r.sha(chunk)))
            streams.append(dict(logical_path=entry['path'], bytes=len(raw),
                                sha256=entry['sha256'], parts=parts,
                                reconstruction='Concatenate part bytes in listed order; do not reserialize.'))
        else:
            generated[entry['path']] = raw
    generated['JSONL_STREAMS.json'] = base.r.encoded(dict(format_version='1.1',
        max_part_bytes=limit, streams=streams))
    result = dict(manifest, format_version='1.1',
        base_assembly_code_sha256=manifest['assembly_code_sha256'],
        assembly_code_sha256=base.r.sha(Path(__file__).read_bytes()), max_jsonl_part_bytes=limit,
        files=[dict(path=name, bytes=len(raw), sha256=base.r.sha(raw))
               for name, raw in sorted(generated.items())])
    generated['OUTPUT_MANIFEST.json'] = base.r.encoded(result)
    if output.exists():
        existing = {p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()}
        base.require(existing <= generated.keys(), 'Unexpected existing output files')
    for name, raw in sorted(generated.items()):
        base.r.immutable(base.safe(output, name), raw)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--max-jsonl-bytes', type=int, default=48 * 1024 * 1024)
    args = parser.parse_args()
    base.require(args.max_jsonl_bytes > 0, 'Shard limit must be positive')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='bavli-assembly-', dir=args.output.parent) as temp:
        base.assemble(args.input, temp, args.source_root)
        result = publish(temp, args.output, args.max_jsonl_bytes)
    print(json.dumps({k: v for k, v in result.items() if k != 'files'}, sort_keys=True))


if __name__ == '__main__':
    main()
