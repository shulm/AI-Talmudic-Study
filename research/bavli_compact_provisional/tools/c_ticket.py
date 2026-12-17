"""Accept chunk IRs into a ticket and build the ticket's compact output.

  python c_ticket.py accept <TICKET> <chunk> <ir.json> --worker NAME [--note TEXT]
  python c_ticket.py build  <TICKET>            # merges accepted chunks, exports output/, writes COVERAGE.json
  python c_ticket.py status <TICKET>

Accepted chunk IRs are copied into <ticket>/chunks/ in Git (incremental saves).
Source packets and Steinsaltz stay in the private work directory.
"""
import argparse, datetime, hashlib, json, os, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compact import export, LAYERS  # noqa: E402
from c_check import run  # noqa: E402

WORK = Path(os.environ.get('BAVLI_C_WORK', 'F:/Talmud_Workspace/bavli_c_work'))
HERE = Path(__file__).resolve().parent.parent


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load(p):
    return json.loads(Path(p).read_bytes())


def dump(p, x):
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def accepted(t):
    p = HERE / t / 'ACCEPTED.json'
    return load(p) if p.exists() else {'ticket': t, 'chunks': {}}


def cmd_accept(a):
    d = WORK / a.ticket / 'chunks' / a.chunk
    rep = run(load(d / 'PACKET.json'), load(a.ir), load(d / 'STEINSALTZ_LOCAL.json'), a.chunk + '_')
    if not rep['ok']:
        print(json.dumps(rep, ensure_ascii=False, indent=1)); sys.exit(1)
    raw = Path(a.ir).read_bytes()
    dst = HERE / a.ticket / 'chunks'; dst.mkdir(parents=True, exist_ok=True)
    (dst / f'{a.chunk}.json').write_bytes(raw)
    acc = accepted(a.ticket)
    acc['chunks'][a.chunk] = {'ir_sha256': sha(raw), 'packet_sha256': sha((d / 'PACKET.json').read_bytes()), 'worker': a.worker,
                              'note': a.note, 'accepted_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                              'units': rep['units'], 'atoms': rep['atoms'], 'atom_kinds': rep['atom_kinds'], 'warnings': len(rep['warnings'])}
    dump(HERE / a.ticket / 'ACCEPTED.json', acc)
    print(json.dumps({'accepted': a.chunk, 'units': rep['units'], 'atoms': rep['atoms'], 'warnings': rep['warnings'][:20]}, ensure_ascii=False))


def merged(t):
    acc = accepted(t)
    plan = load(WORK / t / 'PLAN.json')
    full = load(WORK / t / 'SOURCE_PACKET.json')
    units, cores = [], set()
    for c in plan:
        if c['chunk'] in acc['chunks']:
            ir = load(HERE / t / 'chunks' / f"{c['chunk']}.json")
            if sha((HERE / t / 'chunks' / f"{c['chunk']}.json").read_bytes()) != acc['chunks'][c['chunk']]['ir_sha256']:
                raise SystemExit(f"{c['chunk']}: accepted IR hash changed")
            units += ir['units']
            cores |= {s for u in ir['units'] for s in u['source_ids']}
    pk = dict(full, core=[r for r in full['core'] if r['id'] in cores],
              context=full['context'] + [r for r in full['core'] if r['id'] not in cores])
    return acc, plan, full, pk, {'source_sha256': full['source_sha256'], 'units': units}


def cmd_build(a):
    acc, plan, full, pk, ir = merged(a.ticket)
    rep = run(pk, ir)
    if not rep['ok']:
        print(json.dumps(rep, ensure_ascii=False, indent=1)); sys.exit(1)
    out = HERE / a.ticket / 'output'
    if out.exists():
        shutil.rmtree(out)
    man = export(ir, pk, out)
    status = load(out / 'status.json')
    cov = load(out / 'coverage.json')
    per = {L: {} for L in LAYERS}
    for c in cov:
        k = f"{c['declared_state']}/{c['declared_result']}"
        per[c['layer']][k] = per[c['layer']].get(k, 0) + 1
    done = [r for r in full['core'] if r['id'] in {s for u in ir['units'] for s in u['source_ids']}]
    left = [r for r in full['core'] if r not in done]
    summary = {'ticket': a.ticket, 'tractate': full['tractate'], 'source_sha256': full['source_sha256'],
               'reserved': len(full['core']), 'new_provisional_coordinates': len(done), 'remaining_in_ticket': len(left),
               'next_ref': left[0]['ref'] if left else None, 'chunks_accepted': sorted(acc['chunks']), 'chunks_planned': len(plan),
               'units': len(ir['units']), 'atoms': rep['atoms'], 'atom_kinds': rep['atom_kinds'], 'per_layer_coverage': per,
               'warnings': len(rep['warnings']), 'manifest_sha256': sha((out / 'manifest.json').read_bytes()),
               'qualification': status['C'], 'review_state': 'unreviewed (AI provisional)'}
    dump(HERE / a.ticket / 'COVERAGE.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


def cmd_status(a):
    acc = accepted(a.ticket); plan = load(WORK / a.ticket / 'PLAN.json')
    for c in plan:
        print(c['chunk'], c['first'], '-', c['last'], c['segments'], 'ACCEPTED' if c['chunk'] in acc['chunks'] else 'open')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('accept'); p.add_argument('ticket'); p.add_argument('chunk'); p.add_argument('ir'); p.add_argument('--worker', required=True); p.add_argument('--note', default='')
    p = sp.add_parser('build'); p.add_argument('ticket')
    p = sp.add_parser('status'); p.add_argument('ticket')
    a = ap.parse_args()
    {'accept': cmd_accept, 'build': cmd_build, 'status': cmd_status}[a.cmd](a)
