from base import *
import numpy as np,torch,transformers,sklearn,tokenizers,psutil
from sklearn.feature_extraction.text import TfidfVectorizer
from transformers import AutoModel
start=time.time()
torch.set_num_threads(4)
rev='614241f622f53c4eeff9890bdc4f31cfecc418b3'
tok=tokenizers.Tokenizer.from_file(str(W/'model/tokenizer.json'))
tok.no_padding();tok.no_truncation()
model=AutoModel.from_pretrained(W/'model',local_files_only=True).eval()
L=read(W/'views.json')
q=[]
for t,rx,n in [('Bava Kamma','נזק|שור|גנב|גזל|תשלו|חייב',5),('Bava Metzia','שומר|ממון|מעות|חייב|שכר|מכר|אביד|ריבית',5),('Shabbat','שבת|טלטל|מותר|מלאכ|הוצא',4),('Pesachim','פסח|חמץ|מצה',3),('Berakhot','תפל|תפיל|שמע|מתפלל',3)]:
    ix=[i for i,x in enumerate(L) if x[2]==t and re.search(rx,x[-1])]
    assert len(ix)>=n,(t,len(ix))
    q+=ix[:n]
probes=[('האם השומר חייב אם התרשל','האם השומר חייב אם לא התרשל'),('האם מותר לטלטל כלי בשבת בחצר','האם מותר לטלטל כלי בשבת ברחוב'),('האם המוכר יכול לחזור בו לאחר התשלום','האם הקונה יכול לחזור בו לאחר התשלום')]
texts=[x[-1] for x in L]+[x[-2] for x in L]+sum(map(list,probes),[])
assert len(texts)<=12000
ids=[x.ids for x in tok.encode_batch(['query: '+x for x in texts])]
@torch.no_grad()
def encode():
    z=[]
    for i in range(0,len(ids),16):
        batch=[x[:511]+[x[-1]] if len(x)>512 else x for x in ids[i:i+16]]
        a=torch.nn.utils.rnn.pad_sequence(list(map(torch.tensor,batch)),batch_first=True,padding_value=1)
        m=a.ne(1).long()
        h=model(input_ids=a,attention_mask=m).last_hidden_state
        z.append(torch.nn.functional.normalize((h*m[:,:,None]).sum(1)/m.sum(1)[:,None]).numpy())
    return np.vstack(z)
E=encode()
np.save(W/'emb.npy',E)
N=len(L)
results={};pairs={}
for method,X in [('lex',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),max_features=50000,sublinear_tf=True).fit(texts[:N]).transform(texts)),('e5',E)]:
    def sim(i):
        v=X[i:i+1]@X.T
        return (v.toarray() if hasattr(v,'toarray') else v).ravel()
    def top(i):
        v=sim(i)
        return [int(j) for j in np.argsort(-v[:N],kind='stable') if i%N!=j][:3]
    hits=[]
    for i in q:
        for rank,j in enumerate(top(i),1):
            k=key((i,j))[:8]
            pairs[k]=[texts[i],texts[j]]
            hits.append([k,i,j,rank,float(sim(i)[j])])
    results[method]=dict(hits=hits,raw_query_shared=sum(len(set(top(i))&set(top(i+N))) for i in q),probes=[[float(sim(i)[i+1]),len(set(top(i))&set(top(i+1)))] for i in range(2*N,len(texts),2)],zeros=sum(float(sim(i)[i])==0 for i in range(N)))
save(W/'blind.json',dict(sorted(pairs.items())))
save(O/'retrieval.json',results)
save(O/'index.json',[x[:4] for x in L])
save(O/'encoding.json',dict(revision=rev,packages={x.__name__:x.__version__ for x in [torch,sklearn,transformers,tokenizers,np]},files={p.name:digest(p) for p in (W/'model').iterdir()},tokens=list(map(len,ids)),inputs=[sha(t.encode()) for t in texts],seconds=time.time()-start,cpu=time.process_time(),peak=psutil.Process().memory_info().peak_wset))
print(len(pairs),len(q))
