"""Balanced fixed-effects ANOVA: completely randomized or randomized complete blocks."""
import math
from scipy.stats import f, t, studentized_range


def analyze(data, a, b=1, blocked=True):
    k=a*b
    if a<2 or b<1 or len(data)!=k or not data: raise ValueError('Проверьте число уровней факторов.')
    r=len(data[0])
    if r<2 or any(len(row)!=r for row in data): raise ValueError('Нужно одинаковое число повторностей, не менее двух.')
    if any(not math.isfinite(x) for row in data for x in row): raise ValueError('Допускаются только конечные числа.')
    # Center first to avoid cancellation with large measurement offsets.
    origin=data[0][0]; z=[[x-origin for x in row] for row in data]
    n=k*r; grand=math.fsum(x for row in z for x in row)/n
    means=[math.fsum(row)/r for row in z]
    sst=math.fsum((x-grand)**2 for row in z for x in row)
    ssb=r*math.fsum((m-grand)**2 for m in means)
    blocks=[math.fsum(z[i][j] for i in range(k))/k for j in range(r)]
    ssblocks=k*math.fsum((m-grand)**2 for m in blocks) if blocked else 0.
    # Residual calculated directly, without subtracting near-equal sums of squares.
    sse=math.fsum((z[i][j]-means[i]-(blocks[j]-grand if blocked else 0))**2 for i in range(k) for j in range(r))
    dfe=(k-1)*(r-1) if blocked else k*(r-1); mse=sse/dfe
    sources=[]
    def add(name,ss,df,test=True):
        ms=ss/df
        fv=ms/mse if mse>0 else (math.inf if ms>0 else None)
        sources.append(dict(name=name,ss=ss,df=df,ms=ms,F=fv if test else None,critical=float(f.isf(.05,df,dfe)) if test else None,p=float(f.sf(fv,df,dfe)) if test and fv is not None else None))
    am=[math.fsum(means[i*b+j] for j in range(b))/b for i in range(a)]
    bm=[math.fsum(means[i*b+j] for i in range(a))/a for j in range(b)]
    if b==1: add('Варианты (SSB)',ssb,k-1)
    else:
        ssa=b*r*math.fsum((m-grand)**2 for m in am)
        ss_b=a*r*math.fsum((m-grand)**2 for m in bm)
        ssab=r*math.fsum((means[i*b+j]-am[i]-bm[j]+grand)**2 for i in range(a) for j in range(b))
        add('Фактор А',ssa,a-1);add('Фактор Б',ss_b,b-1);add('Взаимодействие А×Б',ssab,(a-1)*(b-1))
    if blocked: add('Повторности (блоки)',ssblocks,r-1)
    sources.append(dict(name='Ошибка (SSE)',ss=sse,df=dfe,ms=mse,F=None,critical=None,p=None))
    sources.append(dict(name='Общая (SST)',ss=sst,df=n-1,ms=None,F=None,critical=None,p=None))
    def comparison(name,values,rep):
        se=math.sqrt(mse/rep);lsd=float(t.isf(.025,dfe))*math.sqrt(2)*se
        hsd=float(studentized_range.isf(.05,len(values),dfe))*se
        return dict(name=name,means=[v+origin for v in values],se=se,lsd=lsd,hsd=hsd,rep=rep)
    comps=[comparison('Варианты' if b==1 else 'Сочетания А×Б',means,r)]
    if b>1: comps.extend([comparison('Фактор А',am,b*r),comparison('Фактор Б',bm,a*r)])
    return dict(a=a,b=b,r=r,n=n,blocked=blocked,grand=grand+origin,sst=sst,ssb=ssb,sse=sse,ssblocks=ssblocks,dfe=dfe,mse=mse,msb=ssb/(k-1),sources=sources,comparisons=comps,cv=100*ssb/sst if sst else None,cr=100*sse/sst if sst else None,variation=100*math.sqrt(mse)/abs(grand+origin) if grand+origin else None)
