from common import *
i=read(P/'integrity.json')
tables={n:digest(R/'jsonl'/(n+'.jsonl')) for n in sorted(i['tables'])}
assert tables==i['tables']
assert h(''.join(f'{n}:{d}\n' for n,d in tables.items()))==design['source']['release_content_sha256']
assert hashlib.sha256(Path('research/bavli_research_dataset_v1/inputs52.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==design['source']['input_manifest_sha256']
assert digest(Path(i['db']))==i['sqlite_bytes_sha256']
for x in i['source_files'].values():assert digest(Path(i['source'])/x['relative_path'])==x['source_sha256']
save(O/'ACCESS.json',dict(native_evidence=str(P/'integrity.json'),tables=len(tables),sources=len(i['source_files']),pins=design['source']))
