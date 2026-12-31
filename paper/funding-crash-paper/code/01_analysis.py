from lib import *
from concurrent.futures import ProcessPoolExecutor as PE
D=load();d=panel(D);X=['lo','hi']+CTL;S={};out=lambda n,x:x.to_csv(ROOT+f'tables/{n}.csv')
d.to_pickle(RAW+'main_panel.pkl');d.to_csv(RAW+'main_panel.csv.xz',index=False)
S['n']=dict(obs=len(d),coins=d.s.nunique(),weeks=d.w.nunique(),medcoins=float(d.groupby('w').size().median()),start=str(d.w.min().date()),end=str(d.w.max().date()),ncrash=int(d.crash.sum()),njump=int(d.jump.sum()),contracts=len(D['first']),newcoins=int(d[d.new==1].s.nunique()),delisted=int(sum(D['last'][s]<pd.Timestamp('2026-08-31') for s in d.s.unique())))
# T sample by year
Y=[]
for y,e in list(d.groupby(d.w.dt.year))+[('All',d)]: Y.append(dict(year=y,coins=e.s.nunique(),perweek=len(e)/e.w.nunique(),obs=len(e),crashes=int(e.crash.sum()),crash=100*e.crash.mean(),jump=100*e.jump.mean(),vol=100*e.vol.median(),adv=e.adv.median()/1e6,new=100*e.new.mean(),freq=100*(e.nset>3.5).mean(),p10=e.fund.quantile(.1),p50=e.fund.median(),p90=e.fund.quantile(.9),default=100*((e.fund-DEFAULT).abs()<.5).mean()))
out('sample',pd.DataFrame(Y))
G=[]
for z in('lo','mid','hi'):
    e=d[d[z]==1];wk=e.groupby('w').adj.mean();a=sm.OLS(wk.values,np.ones(len(wk))).fit(cov_type='HAC',cov_kwds={'maxlags':4});G.append(dict(g=z,n=len(e),fund=e.fund.mean(),fmed=e.fund.median(),vol=100*e.vol.mean(),p7=100*e.p7.mean(),adv=e.adv.median()/1e6,age=((e.w-e['list']).dt.days).median(),ret=e.ret.mean(),adjmean=wk.mean(),adjt=a.tvalues[0],med=e.adj.median(),sd=e.adj.std(),skew=e.adj.skew(),p1=e.adj.quantile(.01),p99=e.adj.quantile(.99),crash=rate(d,z)[0],crash_se=rate(d,z)[1],jump=rate(d,z,'jump')[0],jump_se=rate(d,z,'jump')[1]))
out('groups',pd.DataFrame(G))
d['dec']=np.ceil(d.rk*10).clip(1,10).astype(int);R=[]
for k,e in d.groupby('dec'):
    e=e.assign(one=1);a,b=rate(e,'one'),rate(e,'one','jump');R.append(dict(dec=k,crash=a[0],cse=a[1],jump=b[0],jse=b[1],fund=e.fund.median()))
out('deciles',pd.DataFrame(R))
# main regressions
d['vb']=d.w.astype(str)+'_'+(d.groupby('w').vol.rank(pct=True)*10).clip(upper=9.999).astype(int).astype(str);M=[]
for y in('crash','jump'):
    for nm,x,fe in(('raw',['lo','hi'],('w',)),('ctl',X,('w',)),('coin',X,('w','s')),('volcell',['lo','hi'],('vb',))):
        t=lpm(d,y,x,fe).loc[[k for k in X if k in x]];M+= [dict(y=y,spec=nm,x=k,b=r.b,se=r.se,t=r.t) for k,r in t.iterrows()]
    t=logit(d,y,X);M+=[dict(y=y,spec='logit',x=k,b=r['or'],se=np.nan,t=r.t,lo=r.lo,hi=r.hi) for k,r in t.iterrows()]
for nm,x,fe in(('raw',['lo','hi'],('w',)),('ctl',X,('w',))): M+=[dict(y='adj',spec=nm,x=k,b=r.b,se=r.se,t=r.t) for k,r in lpm(d,'adj',x,fe).iterrows()]
out('main',pd.DataFrame(M))
# subsamples
e2=d.copy();e2['hi']=((d.hi==1)&(d.fund>DEFAULT+.5))*1.;e2['mid']=1-e2.lo-e2.hi;Q=[]
both=set(d[d.post==0].s)&set(d[d.post==1].s);sc=d[d.s.isin(both)].copy();rk=sc.groupby('w').fund.rank(pct=True,method='first');sc['lo']=(rk<=.1)*1.;sc['hi']=(rk>.9)*1.;sc['mid']=1-sc.lo-sc.hi
h8=d[d.nset<=3.5].copy();rk=h8.groupby('w').fund.rank(pct=True,method='first');h8['lo']=(rk<=.1)*1.;h8['hi']=(rk>.9)*1.;h8['mid']=1-h8.lo-h8.hi
def sub(nm,e):
    for y in('crash','jump'):
        r={z:rate(e,z,y) for z in('lo','mid','hi')};l=lpm(e,y,X);g=logit(e,y,X);q=dict(sample=nm,y=y,obs=len(e),coins=e.s.nunique(),n_all=int(e[y].sum()),all=100*e[y].mean())
        for z in r:q['r_'+z],q['se_'+z],q['n_'+z],q['c_'+z]=r[z]
        for z in('lo','hi'):q['b_'+z],q['t_'+z]=l.loc[z,'b'],l.loc[z,'t'];q['or_'+z],q['orlo_'+z],q['orhi_'+z],q['ort_'+z]=g.loc[z]
        Q.append(q)
for nm,e in(('all',d),('pre',d[d.post==0]),('post',d[d.post==1]),('strict all',e2),('strict pre',e2[e2.post==0]),('strict post',e2[e2.post==1]),('old post',d[(d.post==1)&(d.new==0)]),('new post',d[d.new==1]),('same pre',sc[sc.post==0]),('same post',sc[sc.post==1]),('8h pre',h8[h8.post==0]),('8h post',h8[h8.post==1])): sub(nm,e)
for y in range(2021,2027): sub(str(y),d[d.w.dt.year==y])
out('sub',pd.DataFrame(Q));I=[]
for nm,e,P in(('period',d,'post'),('strict period',e2,'post'),('new vs old, post',d[d.post==1],'new'),('same coins period',sc,'post'),('8h period',h8,'post')):
    f_,XP=inter(e,X,P)
    if P=='new': XP=XP+['new']
    for y in('crash','jump'):
        l=lpm(f_,y,XP);g=logit(f_,y,XP)
        for z in('loP','hiP'): I.append(dict(test=nm,y=y,x=z,b=l.loc[z,'b'],t=l.loc[z,'t'],**{'or':g.loc[z,'or'],'orlo':g.loc[z,'lo'],'orhi':g.loc[z,'hi'],'ort':g.loc[z,'t']}))
    if nm=='same coins period': l=lpm(f_,'crash',XP,('w','s'));I.append(dict(test='same coins, coin FE',y='crash',x='hiP',b=l.loc['hiP','b'],t=l.loc['hiP','t']))
out('inter',pd.DataFrame(I))
# reweighting
d['ag']=(d.w-d['list']).dt.days;d['cell']=pd.qcut(d.vol,5,labels=False).astype(str)+pd.qcut(d.adv,4,labels=False).astype(str)+pd.cut(d.ag,[0,180,365,1e5],labels=False).astype(str);S['rew']={}
for z in('hi','mid'):
    A,B=[d[(d.post==t)&(d[z]==1)] for t in(0,1)];sh=A.cell.value_counts(normalize=True);rt=B.groupby('cell').crash.mean();k=sh.index.intersection(rt.index);S['rew'][z]=[100*A.crash.mean(),100*B.crash.mean(),100*(sh[k]*rt[k]).sum()/sh[k].sum()]
S['newshare']=dict(hi25=100*d[(d.hi==1)&(d.w.dt.year==2025)].new.mean(),hi26=100*d[(d.hi==1)&(d.w.dt.year==2026)].new.mean(),crashhi=100*d[(d.hi==1)&(d.post==1)&(d.crash==1)].new.mean())
S['default_hi']={int(y):100*((e.fund-DEFAULT).abs()<.5).mean() for y,e in d[d.hi==1].groupby(d.w.dt.year)}
x=d[(d.hi==1)&(d.post==0)];S['default_crash_pre']=int(x[(x.fund-DEFAULT).abs()<.5].crash.sum())
# power
from scipy.stats import fisher_exact
a=d[d.post==0];nh,nm_=int(a.hi.sum()),int(a.mid.sum());p0=a[a.mid==1].crash.mean();rng=np.random.default_rng(1)
S['power']={str(k):float(np.mean([fisher_exact([[u,nh-u],[v,nm_-v]])[1]<.05 for u,v in zip(rng.binomial(nh,p0*k,1000),rng.binomial(nm_,p0,1000))])) for k in(2,2.5,3)}
# samples of earlier studies / universe size
T12=[s+'USDT' for s in 'BTC ETH BNB XRP ADA DOGE SOL LTC LINK AVAX LUNA FTT'.split()];U=[]
for nm,kw in(('12 large coins (thirds)',dict(coins=T12,cut=1/3,minc=6,adv=0)),('Top 10',dict(top=10,minc=10)),('Top 20',dict(top=20,minc=20)),('Top 50',dict(top=50)),('Top 100',dict(top=100)),('Top 200',dict(top=200)),('All coins',{})):
    e=panel(D,**kw);l=lpm(e,'crash',X);U.append(dict(u=nm,obs=len(e),coins=e.s.nunique(),nc=int(e.crash.sum()),r_lo=rate(e,'lo')[0],r_mid=rate(e,'mid')[0],r_hi=rate(e,'hi')[0],b_lo=l.loc['lo','b'],se_lo=l.loc['lo','se'],t_lo=l.loc['lo','t'],b_hi=l.loc['hi','b'],se_hi=l.loc['hi','se'],t_hi=l.loc['hi','t']))
out('universe',pd.DataFrame(U))
# BTC, ETH: Schmeling et al. style, realized skewness of next 30 daily returns on standardized funding
B=[]
for s in('BTCUSDT','ETHUSDT'):
    r=D['r'][s];sk=r[::-1].rolling(30).skew()[::-1].shift(-1);wd=r[::-1].rolling(30).min()[::-1].shift(-1)*100;rr=(D['c'][s].shift(-30)/D['c'][s]-1)*100;x=D['f'][s].rolling(7).mean()*36500
    for pn,a,b in(('2020-01 to 2022-01','2020','2022-01-31'),('2022-02 to 2026-08','2022-02','2026-08'),('Full','2020','2026-08')):
        for yn,y in(('skew',sk),('worst day',wd),('return',rr)):
            q=pd.concat({'y':y,'x':x},axis=1).loc[a:b].dropna();z=(q.x-q.x.mean())/q.x.std();m=sm.OLS(q.y,sm.add_constant(z)).fit(cov_type='HAC',cov_kwds={'maxlags':45});B.append(dict(coin=s[:3],period=pn,y=yn,b=m.params.x,t=m.tvalues.x,n=len(q),fund=q.x.mean()))
out('btceth',pd.DataFrame(B))
# horizon curves
H=[]
for h in list(range(1,29)):
    ok=D['c'].notna();su=sorted(d.w.unique());adj=(D['cf'].shift(-h)/D['c']-1).loc[su]*100;m=adj.stack().rename('r');m.index.names=['w','s'];z=d[['w','s','lo','mid','hi']].merge(m.reset_index(),on=['w','s']);z['w']=pd.to_datetime(z.w);z=z[z.w+pd.Timedelta(days=h)<='2026-08-31'];z['a']=z.r-z.groupby('w').r.transform('median');z['crash']=(z.a<=-25)*1.;z['jump']=(z.a>=25)*1.
    for g in('lo','mid','hi'): a,b=rate(z,g),rate(z,g,'jump');H.append(dict(h=h,g=g,crash=a[0],cse=a[1],jump=b[0],jse=b[1]))
out('horizon',pd.DataFrame(H))
# event study around crash weeks: funding and price
E_=[];P=np.log(D['cf']);med=P.sub(0)
for g in('lo','hi'):
    ev=d[(d.crash==1)&(d[g]==1)]
    for k in range(-28,15):
        fv=[];pv_=[]
        for w,s in zip(ev.w,ev.s):
            t=w+pd.Timedelta(days=k)
            if t in D['f'].index and t<=D['last'][s]: fv.append(D['f'].at[t,s]*36500);pv_.append(100*np.exp(P.at[t,s]-P.at[w,s]))
        E_.append(dict(g=g,k=k,fund=np.nanmedian(fv),f25=np.nanpercentile(fv,25),f75=np.nanpercentile(fv,75),price=np.nanmedian(pv_),p25=np.nanpercentile(pv_,25),p75=np.nanpercentile(pv_,75),n=len(fv)))
out('event',pd.DataFrame(E_))
out('cases',pd.concat([d[(d[g]==1)&(d.post==p)&(d.crash==1)&(d.adv>=2e7)].nsmallest(3,'adj').assign(g=g) for g in('lo','hi') for p in(0,1)])[['w','s','g','fund','ret','adj','adv']])
json.dump(S,open(ROOT+'tables/scalars.json','w'),indent=1,default=float)
