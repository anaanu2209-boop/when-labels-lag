"""Late signals · local analysis of the bundled research snapshot."""
import csv
import math
import random
from functools import lru_cache
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
with (ROOT / 'data/bikes.csv').open() as f:
    DAYS, COUNTS = zip(*[(r['date'], int(r['rentals'])) for r in csv.DictReader(f)])
START = 365
METHODS = ('frozen','rolling','adaptive')

def dot(x,y):
    return sum(a*b for a,b in zip(x,y))

def features(y,t):
    phase = 2*math.pi*t/365.25
    return [1.0, t/365, math.cos(phase), math.sin(phase), int(t%7 < 2),
            *(y[t-k]/1000 for k in (7,14,21,28))]

def predict(y,delay,model):
    # Recursive least squares. Initial inverse I corresponds to ridge penalty 1.
    p = len(features(y,28))
    inv = [[float(i==j) for i in range(p)] for j in range(p)]
    beta = [0.0]*p
    out = [None]*28
    for t in range(28,len(y)):
        last = t-delay-1
        if model=='weekly':
            out.append(y[t-7])
            continue
        if last>=28:
            x = features(y,last)
            u = [dot(r,x) for r in inv]
            den = 1+dot(x,u)
            err = y[last]/1000-dot(x,beta)
            beta = [b+e*err/den for b,e in zip(beta,u)]
            inv = [[a-e*f/den for a,f in zip(r,u)] for r,e in zip(inv,u)]
        out.append(max(0,1000*dot(features(y,t),beta)))
    return out

def radius(scores,alpha):
    # Cap to the largest observation when the formal rank is unavailable.
    rank = math.ceil((len(scores)+1)*(1-alpha)-1e-10)
    return sorted(scores)[min(len(scores),max(1,rank))-1]

def replay(y,model,target,window,delay,gain):
    centers = predict(y,delay,model)
    resid = [abs(y[i]-p) if p is not None else None for i,p in enumerate(centers)]
    alpha = level = (100-target)/100
    frozen = radius(resid[START-delay-window:START-delay],alpha)
    rows = []
    for t in range(START,len(y)):
        arrived = t-delay-1
        if arrived>=START:
            miss = 1-rows[arrived-START]['adaptive_hit']
            level = min(.5,max(.01,level+gain/100*(alpha-miss)))
        past = resid[t-delay-window:t-delay]
        pred = centers[t]
        r = dict(date=DAYS[t],known_through=DAYS[arrived],observed=y[t],prediction=pred,
                 adaptive_alpha=level)
        for name,q in zip(METHODS,(frozen,radius(past,alpha),radius(past,level))):
            lo,hi = max(0,pred-q),pred+q
            r[name+'_lo'],r[name+'_hi'] = lo,hi
            r[name+'_hit'] = int(lo<=y[t]<=hi)
            r[name+'_score'] = hi-lo+2/alpha*max(lo-y[t],y[t]-hi,0)
        rows.append(r)
    return rows

def paired_blocks(values,block=14,reps=1000):
    # Circular moving-block resampling of paired, already issued score differences.
    rng = random.Random(2026)
    n = len(values)
    twice = values*2
    full = [sum(twice[i:i+block]) for i in range(n)]
    sims = []
    for _ in range(reps):
        start = rng.randrange(n)
        s = sum(rng.choices(full,k=n//block))+sum(twice[start:start+n%block])
        sims.append(s/n)
    sims.sort()
    return [sims[int(reps*.025)],sims[int(reps*.975)-1]]

def forecast(**params):
    rows = replay(COUNTS,**params)
    summary = {}
    for name in METHODS:
        hits = [r[name+'_hit'] for r in rows]
        windows = [sum(hits[i:i+28])/28 for i in range(len(rows)-27)]
        for i,r in enumerate(rows):
            r[name+'_local'] = windows[i-27] if i>=27 else None
        worst = windows.index(min(windows))
        summary[name] = dict(coverage=mean(hits), misses=hits.count(0),
                             width=mean(r[name+'_hi']-r[name+'_lo'] for r in rows),
                             score=mean(r[name+'_score'] for r in rows),
                             worst=min(windows), start=rows[worst]['date'], end=rows[worst+27]['date'])
    diff = [r['adaptive_score']-r['rolling_score'] for r in rows]
    return dict(summary=summary,rows=rows,delta=mean(diff),interval=paired_blocks(diff),
                source='UCI Bike Sharing, 10.24432/C5W894, daily totals (CC BY 4.0)')


OPTIONS = {
    "forecast": {
        "model": [
            "ridge",
            "weekly"
        ],
        "target": [
            90,
            80,
            95
        ],
        "window": [
            90,
            45,
            180
        ],
        "delay": [
            2,
            0,
            6
        ],
        "gain": [
            2,
            1,
            5
        ]
    }
}
RUNNERS = {"forecast": forecast}

@lru_cache(maxsize=24)
def run(project,query=()):
    opts = OPTIONS[project]
    if len(dict(query))!=len(query) or set(dict(query))-set(opts):
        raise ValueError('Unexpected or repeated control')
    values = {}
    for key,choices in opts.items():
        raw = dict(query).get(key,str(choices[0]))
        matches = [v for v in choices if str(v)==raw]
        if not matches:
            raise ValueError('Invalid value for '+key)
        values[key] = matches[0]
    result = RUNNERS[project](**values)
    return dict(result,project=project,parameters=values,version='2.0')
