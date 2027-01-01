"""Small dependency-free simulator for finite patterns in infinite B3/S23."""
from collections import Counter
from pathlib import Path
import re

def read(name):
    raw = Path(__file__).with_name(name + '.rle').read_text()
    data = ''.join(line.strip() for line in raw.splitlines() if not line.startswith(('x','#')))
    assert re.fullmatch(r'[0-9ob$]+!', data)
    cells = set()
    x = y = 0
    for n, c in re.findall(r'(\d*)([$ob])',data):
        n = int(n or 1)
        if c == '$':
            x, y = 0, y + n
        else:
            if c == 'o':
                cells.update((x+i,y) for i in range(n))
            x += n
    return cells

N = tuple((i,j) for i in [-1,0,1] for j in [-1,0,1] if i or j)
def step(cells):
    counts=Counter((x+i,y+j) for x,y in cells for i,j in N)
    return {p for p,n in counts.items() if n==3 or (n==2 and p in cells)}

def shift(cells,x0,y0):
    return {(x+x0,y+y0)for x,y in cells}

def low(cells):
    return tuple(map(min,zip(*cells))) if cells else (0,0)

def norm(cells):
    x,y=low(cells)
    return frozenset(shift(cells,-x,-y))

def form(cells,i):
    return {((y if i&1 else x)*(-1 if i&2 else 1),(x if i&1 else y)*(-1 if i&4 else 1)) for x,y in cells}

def groups(s):
    s=set(s)
    while s:
        one=s.pop()
        tmp=[one]
        cluster={one}
        while tmp:
            x,y=tmp.pop()
            for i,j in N:
                p=(x+i,y+j)
                if p in s:
                    s.remove(p)
                    cluster.add(p)
                    tmp.append(p)
        yield cluster

def evolve(s,t):
    for _ in range(t): s=step(s)
    return s

def delta(s,t):
    return tuple(y-x for x,y in zip(low(s),low(t)))

def is_glider(c):
    if len(c)!=5:return False
    u=evolve(c,4)
    return norm(u)==norm(c) and all(abs(x)==1 for x in delta(c,u))
