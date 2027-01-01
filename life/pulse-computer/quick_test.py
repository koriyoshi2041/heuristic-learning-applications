"""Check exported datasets and the 8/16 bit controls against the same field evaluator."""
from machine import *
import csv
def verify():
    certify()
    g=layout(8)
    assert json.loads(json.dumps(g))==json.load(open(ROOT/'field8.json'))
    f=Field(g)
    r=initial(8,0,1,[3,3])
    with (ROOT/'check/period.csv').open()as file:
        for i,row in enumerate(csv.DictReader(file)):
            assert signature(r)==tuple(int(row[k])for k in ['A','B','P'])
            assert (r==initial(8,0,1,[3,3]))==(i in (0,384))
            r=f.word(r)
        assert i==384
    g=layout(16,3)
    assert json.loads(json.dumps(g))==json.load(open(ROOT/'field16x8.json'))
    f=Field(g)
    r=initial(16,0,1,[3,3,2,3,1,3,0,3])
    with (ROOT/'check/wide/words.csv').open()as file:
        for i,row in enumerate(csv.DictReader(file)):
            assert signature(r)==tuple(int(row[k])for k in ['A','B','nextPC'])
            r=f.word(r)
        assert i==24
    print('Reconstructed 8-bit and 16-bit shifts agree with both scalar-grid records.')
if __name__=='__main__':verify()
