from frame import *
from tokenizers import Tokenizer
P=read(O/'priority.json')
risk=read(O/'audit.json')['risk']
locks={}
for letter in 'AB':
    for n in range(2):
        p=W/f'read{letter}{n}.json'
        locks[p.name]=digest(p)
        assert locks[p.name]==p.with_suffix('.sha256').read_text(encoding='utf-8-sig').strip().lower()
def reader(letter):
    items=[x for n in range(2) for x in read(W/f'read{letter}{n}.json')]
    assert sorted(x['id'] for x in items)==list(range(len(P)))
    return sorted(items,key=lambda x:x['id'])
A,Bb=map(reader,'AB')
public=(B/'reports/QUERY_EXAMPLES.md').read_text(encoding='utf8')
extra={i for r,i in byref.items() if r in public}
extra_groups=expand({g for g in sp if extra&sp[g]})
L=read(O/'index.json')
hits=read(O/'retrieval.json')
queries={L[i][1] for m in hits.values() for k,i,*_ in m['hits']}
print('prior example overlaps',extra_groups&queries,[(j,x['group']) for j,x in enumerate(P) if x['group'] in extra_groups or extra.intersection(x['context'])])
tok=Tokenizer.from_file(str(W/'model/tokenizer.json'))
def render(question,conditions,alternatives):
    assert question and conditions and 2<=len(set(alternatives))==len(alternatives)<=4
    return [question+' '+conditions,*alternatives]
ref=[];receipt=[];menus={};labels=[];quotes=0
for j,(a,b,x) in enumerate(zip(A,Bb,P)):
    g=x['group'];r=risk[str(j)]
    packet=W/f'batch{j//80}'/f'{j:03}.txt'
    assert digest(packet)==r['packet']
    for v in (a,b):
        if v['exclude']:continue
        for p in v['positions']:
            assert p['quote'] and any(p['evidence_ref'] in line and p['quote'] in line for line in packet.read_text(encoding='utf8').splitlines()),(j,p)
            quotes+=1
    if a['exclude'] or b['exclude']:status='both_exclude' if a['exclude'] and b['exclude'] else 'disagreement'
    elif g in extra_groups or extra.intersection(x['context']):status='public_example'
    elif any(r[k] for k in ('external_occurrences','external_segments','duplicates')):status='link_quarantine'
    elif j==10:status='challenged_proposal'
    else:
        assert j in [6,8,12,14,18,21,28,29,30,31,39]
        assert {(p['holder'],p['choice'],p['reporter']) for p in a['positions']}=={(p['holder'],p['choice'],p['reporter']) for p in b['positions']}
        # Coordinator comparison after both locks. Use A, clarifying common context.
        c={29:'אדם שבת בדרך וגילה שהוא סמוך לעיר בלי שהתכוון לכך',28:'אבדה הטעונה הכרזה בתקופת העלייה לרגל כשאין יודעים מיהו הבעלים',8:'בעל הפונדק הנכרי הגיע בשבת',21:'אבל בשבת בפרהסיה ללא מנעלים ובעטיפת אבלות ניכרת',30:'ביום טוב ראשון של סוכות כשהגביה שוב לשם ערבה',39:'בשבת לצורך אורחים מאוצר גדול שכבר התחילו בו מבעוד יום ואין מרוקנים אותו'}.get(j,a['conditions'])
        m=render({8:'האם לשכור רשות בשבת?',18:'האם להשאיר מקום אחיזה חשוף בלולב?',28:'עד מתי מכריזים על האבדה?'}.get(j,a['question']),c,a['alternatives'])
        n=[len(tok.encode('query: '+t).ids) for t in m]
        assert max(n)<=512
        menus[g]=m
        for p in a['positions']:
            assert p['holder'] not in ' '.join(m) and p['chain'][-1]==p['holder']
            labels.append([g,p['holder'],p['choice']])
        status='paired_scoped'
        ref.append(dict(id=j,group=g,tokens=n,menu_sha256=sha(json.dumps(m,ensure_ascii=False).encode()),positions=[dict(person=key(p['holder']),ref=p['evidence_ref'],quote_sha=sha(p['quote'].encode()),transmitted=bool(p['reporter'])) for p in a['positions']]))
    receipt.append([j,not bool(a['exclude']),not bool(b['exclude']),status])
save(W/'menus.json',menus);save(W/'labels.json',labels)
degree=Counter(p for g,p,y in labels)
print(Counter(x[-1] for x in receipt),len(labels),len(degree),Counter(degree.values()),quotes)
save(O/'review.json',dict(locks=locks,extra_public_groups=sorted(extra_groups),quotes_matched=quotes,decisions=receipt,reference=ref,menus=digest(W/'menus.json'),labels=digest(W/'labels.json'),degree_hist=Counter(degree.values())))
