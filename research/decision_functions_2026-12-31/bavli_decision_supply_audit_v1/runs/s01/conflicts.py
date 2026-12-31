from cards import cases
from inputs import *
disputed={3:'direct holder vs precedent',4:'analogy as selected answer vs no assignment',
    15:'two alternatives vs three',18:'competing holder vs objection',
    28:'interpreted stance vs holder',29:'alternate transmissions and holder vs interpretation',
    32:'civil procedure scope vs uncertain'}
(U/'C').mkdir(exist_ok=True)
for c in cases():
    j=c['index']
    if j not in disputed:continue
    row=dict(packet=read(U/'A'/f'b{j//8}.json')[j%8],issue=disputed[j],originals=[
        read(U/r/f'r{j//8}.json')[j%8] for r in 'AB'])
    path=U/'C'/f'conflict{j}.json'
    assert not path.exists() and row['packet']['id']==j and all(x[0]==j for x in row['originals'])
    save(path,row)
