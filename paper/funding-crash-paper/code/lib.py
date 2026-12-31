import pandas as pd,numpy as np,statsmodels.api as sm,warnings,json,os
warnings.filterwarnings('ignore')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';RAW=os.environ.get('RAW',ROOT+'data/')
CTL=['lv','p7','p30','la'];DEFAULT=10.95
def load():
    F,K=(pd.read_csv(RAW+x+'.csv.xz',parse_dates=['day'],float_precision='round_trip',keep_default_na=True) for x in('funding','klines'));EX=set(open(ROOT+'data/excluded_contracts.txt').read().split())
    pv=lambda d,x:d.pivot(index='day',columns='sym',values=x)
    f=pv(F,'f');keep=sorted(s for s in set(K.sym)&set(f) if s not in EX);days=pd.date_range('2020-01-01','2026-08-31')
    f,nset,c,v,low=(x[keep].reindex(days) for x in(f,pv(F,'nf'),pv(K,'close'),pv(K,'qv'),pv(K,'low')))
    c=c.where(v>0);last=c.apply(lambda s:s.last_valid_index());first=c.apply(lambda s:s.first_valid_index());c=c.ffill(limit=3).where(c.bfill().notna())
    r=c.pct_change(fill_method=None)
    return dict(f=f,n=nset,c=c,v=v,low=low,r=r,cf=c.ffill(),vol=r.rolling(30,min_periods=25).std(),adv=v.rolling(30,min_periods=25).mean(),age=c.notna().cumsum(),first=first,last=last,days=days)
def panel(D,h=7,th=25,kind='adj',adv=5e6,top=None,cut=.1,lb=7,age=37,absf=None,nodel=False,minc=30,coins=None):
    c,cf,days=D['c'],D['cf'],D['days'];sig=D['f'].rolling(lb,min_periods=lb).mean();ok=c.notna()&sig.notna()&D['vol'].notna()&(D['age']>=age)&(D['adv']>=adv)
    if coins: ok&=pd.DataFrame({s:s in coins for s in c},index=days)
    if top: ok&=D['adv'].where(ok).rank(axis=1,ascending=False)<=top
    if nodel: L=D['last'];ok&=pd.DataFrame({s:(days+pd.Timedelta(days=30)<=L[s])|(L[s]>=days[-1]) for s in c},index=days)
    su=[d for d in days if d+pd.Timedelta(days=h)<=days[-1]];su=[d for d in su if d.dayofweek==6][::h//7] if h>=7 else su[::h]
    st=lambda x:x.where(ok).loc[su].stack()
    q=dict(fund=st(sig)*36500,ret=st(cf.shift(-h)/c-1)*100,vol=st(D['vol']),p7=st(c/c.shift(7)-1),p30=st(c/c.shift(30)-1),adv=st(D['adv']),nset=st(D['n'].rolling(7,min_periods=1).mean()),nf=st(D['f'].fillna(0)[::-1].rolling(h).sum()[::-1].shift(-1))*100)
    if kind=='low': q['low']=st(D['low'][::-1].rolling(h,min_periods=1).min()[::-1].shift(-1)/c-1)*100
    d=pd.concat(q,axis=1).dropna();d.index.names=['w','s'];d=d.reset_index();d=d[d.groupby('w').s.transform('size')>=minc].copy();g=d.groupby('w')
    d['adj']=d.ret-g.ret.transform('median');d['rk']=g.fund.rank(pct=True,method='first')
    if absf: d['lo']=(d.fund<=-absf)*1.;d['hi']=(d.fund>=absf)*1.
    else: d['lo']=(d.rk<=cut)*1.;d['hi']=(d.rk>1-cut)*1.
    s=d.vol*100*h**.5
    if kind=='adj': d['crash'],d['jump']=(d.adj<=-th)*1.,(d.adj>=th)*1.
    if kind=='raw': d['crash'],d['jump']=(d.ret<=-th)*1.,(d.ret>=th)*1.
    if kind=='z': d['crash'],d['jump']=(d.adj<=-th*s)*1.,(d.adj>=th*s)*1.
    if kind=='pct': rr=g.ret.rank(pct=True);d['crash'],d['jump']=(rr<=th/100)*1.,(rr>1-th/100)*1.
    if kind=='low': d['crash'],d['jump']=(d.low<=-th)*1.,np.nan
    d['mid']=1-d.lo-d.hi;d['lv']=np.log(d.vol);d['la']=np.log(d.adv);d[['p7','p30']]=d[['p7','p30']].clip(-1,3)
    d['post']=(d.w>='2024')*1.;d['q']=d.w.dt.to_period('Q').astype(str);d['list']=d.s.map(D['first']);d['new']=(d['list']>='2024-01-01')*1.
    return d
def tw(cov): # Cameron-Gelbach-Miller two-way clustering
    V=np.diag(cov['w'])+np.diag(cov['s'])-np.diag(cov['h']);m=np.maximum(np.diag(cov['w']),np.diag(cov['s']));return np.sqrt(np.where(V>0,V,m))
def lpm(e,y,X,fe=('w',)):
    u=e[[y]+X].astype(float)
    for _ in range(1 if len(fe)==1 else 40):
        for g in fe:u=u-u.groupby(e[g]).transform('mean')
    M=sm.OLS(u[y],u[X]);c={g:np.asarray(M.fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(e[g])[0]}).cov_params()) for g in('w','s')};b=M.fit(cov_type='HC1');c['h']=np.asarray(b.cov_params());s=tw(c)
    return pd.DataFrame({'b':b.params.values*(100 if y in('crash','jump') else 1),'se':s*(100 if y in('crash','jump') else 1)},index=X).assign(t=lambda z:z.b/z.se)
def logit(e,y,X):
    e=e[e.groupby('q')[y].transform('sum')>0];Z=pd.concat([e[X].astype(float),pd.get_dummies(e.q,drop_first=True).astype(float)],axis=1);Z=sm.add_constant(Z.loc[:,Z.std()>0]);M=sm.GLM(e[y],Z,family=sm.families.Binomial())
    c={g:np.asarray(M.fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(e[g])[0]}).cov_params()) for g in('w','s')};b=M.fit(cov_type='HC1');c['h']=np.asarray(b.cov_params());s=pd.Series(tw(c),Z.columns)
    k=[x for x in X if x in Z];return pd.DataFrame({'or':np.exp(b.params[k]),'lo':np.exp(b.params[k]-1.96*s[k]),'hi':np.exp(b.params[k]+1.96*s[k]),'t':b.params[k]/s[k]})
def rate(e,z,y='crash'):
    x=e[e[z]==1];p=x[y].mean();n=len(x);r=x[y]-p;g=r.groupby(x.w).sum();return p*100,100*np.sqrt((g**2).sum())/n if n else np.nan,n,int(x[y].sum())
def inter(e,X,P): 
    e=e.copy()
    for x in X:e[x+'P']=e[x]*e[P]
    return e,X+[x+'P' for x in X]
