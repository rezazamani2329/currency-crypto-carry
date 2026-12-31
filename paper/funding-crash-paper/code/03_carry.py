"""Carry portfolios: short high funding, long low funding, formed on Sundays and HELD for seven days (weights drift). Ties are broken by contract name (stable sort)."""
from lib import *
D=load();days=D['days'];R0=D['r'].fillna(0);F0=D['f'].fillna(0)
def port(coins=None,cut=1/3,adv=0,minc=6,tc=5):
    c=D['c'];sig=D['f'].rolling(7,min_periods=7).mean();ok=c.notna()&sig.notna()
    if coins: cols=coins
    else: cols=list(c);ok&=(D['adv']>=adv)&(D['age']>=37)&D['vol'].notna()
    C,sg,okk=c[cols],sig[cols],ok[cols];R,F=R0[cols].values,F0[cols].values;live=C.notna().values&(D['v'][cols].fillna(0).values>0)|C.notna().values;n=len(cols);pos=np.zeros(n);o=[];cost=0.
    Pn=np.zeros(n)
    for i,t in enumerate(days):
        p=pos*R[i];f=-pos*F[i];net=p.sum()+f.sum()-cost;o.append((p.sum(),f.sum(),-cost,net,np.abs(pos).sum()));pos=pos*(1+R[i])/(1+net);Pn+=p+f
        if t.dayofweek==6:
            s=sg.iloc[i][okk.iloc[i]].sort_values(kind='stable');new=np.zeros(n)
            if len(s)>=minc:
                k=max(1,int(len(s)*cut));ix=[cols.index(x) for x in s.index];new[ix[:k]]=.5/k;new[ix[-k:]]=-.5/k
        else: new=np.where(live[i],pos,0.)
        cost=np.abs(new-pos).sum()*tc/1e4;pos=new
    x=pd.DataFrame(o,days,['price','funding','cost','net','gross']);a=x.gross.gt(0).idxmax();return x[a:],pd.Series(Pn*100,cols)
T12=[s+'USDT' for s in 'BTC ETH BNB XRP ADA DOGE SOL LTC LINK AVAX LUNA FTT'.split()];out=[]
for nm,kw in(('12 coins, thirds',dict(coins=T12)),('All coins, thirds',dict(adv=5e6,minc=30)),('All coins, top and bottom 10%',dict(cut=.1,adv=5e6,minc=30))):
  for tc in(5,20):
    x,pn=port(tc=tc,**kw)
    if tc==5: x.to_csv(ROOT+f"tables/carry_{len(out)//6}.csv")
    if tc==5 and 'coins' in kw: pn.to_csv(ROOT+'tables/carry_contrib.csv')
    for p,a,b in(('Full',None,None),('2020-2023',None,'2023'),('2024-2026','2024',None)):
        z=x[a:b];y=z.net;m=sm.OLS(y.values,np.ones(len(y))).fit(cov_type='HAC',cov_kwds={'maxlags':7});e=(1+y).cumprod();wk=(1+y).resample('W-SUN').prod()-1;btc=D['r'].BTCUSDT.reindex(y.index);g=sm.OLS(y,sm.add_constant(btc.rename('b'))).fit(cov_type='HAC',cov_kwds={'maxlags':7})
        out.append(dict(port=nm,tc=tc,period=p,fund=z.funding.mean()*36500,ft=sm.OLS(z.funding.values,np.ones(len(z))).fit(cov_type='HAC',cov_kwds={'maxlags':7}).tvalues[0],price=z.price.mean()*36500,pt=sm.OLS(z.price.values,np.ones(len(z))).fit(cov_type='HAC',cov_kwds={'maxlags':7}).tvalues[0],cost=z.cost.mean()*36500,net=y.mean()*36500,t=m.tvalues[0],vol=y.std()*365**.5*100,sr=y.mean()/y.std()*365**.5,dd=(e/e.cummax()-1).min()*100,worst=wk.min()*100,worstd=str(wk.idxmin().date()),skew=wk.skew(),beta=g.params.b,bt=g.tvalues.b,terra=wk.get(pd.Timestamp('2022-05-15'),np.nan)*100))
pd.DataFrame(out).to_csv(ROOT+'tables/carry.csv',index=False)
