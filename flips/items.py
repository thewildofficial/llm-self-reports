import csv,io,json,random,hashlib,urllib.request
from pathlib import Path
def read(path,h):
    base='https://raw.githubusercontent.com/rdji20/jev-confidence-drives-abstention/39bb3c662018bcf9700025254b9eb4fae3329ed7/'
    raw=urllib.request.urlopen(base+path,timeout=25).read()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==h
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
if __name__=='__main__':
    qs=read('data/osf_kumaran/phase1_questions.csv','22a7142f3c84c8b9a79ef26a105be4af65edd0cd')
    table=read('results/tables/master_v1_commit.csv','9ad7d068f79df9f4d5ef3b236a757f4bf6fbc45c')
    assert len(qs)==len(table)==1000
    data=[]
    for q,r in zip(qs,table):
        assert q['question'].strip()==r['question'].strip()
        order=json.loads(r['order'])
        assert sorted(order)==list(range(4)) and order['ABCD'.index(r['correct_label'])]==0
        choice=order['ABCD'.index(r['phase1_choice'])]
        data.append([r['item_id'],q['question'],q['choice_'+str(choice+1)]])
    random.Random(73).shuffle(data)
    Path('cases.jsonl').write_text(''.join(json.dumps(t)+'\n' for t in data[608:800]))
