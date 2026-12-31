"""Turns the CSV results into the LaTeX tables used in the paper (tables/tex/*.tex), so no table number is typed by hand."""
from lib import *
os.makedirs(ROOT+'tables/tex',exist_ok=True);T=lambda n:pd.read_csv(ROOT+f'tables/{n}.csv')
f=lambda v,k=2:(f'{v:,.{k}f}' if not pd.isna(v) else '').replace('-0' if abs(v)<.5 and k==0 else '~~','0').replace('-','$-$')
t=lambda v:f'({f(v,1)})'
W=lambda n,L:open(ROOT+f'tables/tex/{n}.tex','w').write('\n'.join(x if x.startswith('\\') and not x.startswith('\\quad') else x+r' \\' for x in L)+'\n')
s=T('sample');W('sample',[' & '.join([str(r.year) if r.year!='All' else r'\midrule All years',f(r.coins,0),f(r.perweek,0),f(r.obs,0),f(r.crashes,0),f(r.crash),f(r.jump),f(r.vol,1),f(r.adv,0),f(r.p10,0),f(r.p50,0),f(r.p90,0),f(r['new'],0)])+(r' \\' if r.year=='All' else '') for r in s.itertuples(index=False) for r in [pd.Series(r._asdict() if 'new' in r._fields else dict(zip(s.columns,r)))]])
g=T('groups').set_index('g').loc[['lo','mid','hi']];L=[('Coin-weeks','n',0),('Average funding (percent a year)','fund',1),('Median funding (percent a year)','fmed',1),('Daily volatility (percent)','vol',1),('Median daily volume (million dollars)','adv',1),('Median days since listing','age',0),('Return in the past week (percent)','p7',1),(r'\midrule Return in the next week (percent)','ret',2),('Median return minus median coin (points)','med',2),('Worst 1 percent of outcomes (points)','p1',1),('Best 1 percent of outcomes (points)','p99',1),('Crash rate (percent)','crash',2),('SE','crash_se',2),('Jump rate (percent)','jump',2),('SE','jump_se',2)]
W('groups',[(n if n!='SE' else r'\quad standard error')+' & '+' & '.join(f(v,k) if n!='SE' else f'[{f(v,k)}]' for v in g[c])+(r' \\' if n.startswith('\\') else '') for n,c,k in L])
m=T('main');N=dict(lo='Low funding',hi='High funding',lv='Log volatility',p7='Return, past week',p30='Return, past 30 days',la='Log volume');SP=['raw','ctl','volcell','coin','logit']
def reg(y,sp):
    z=m[m.y==y].set_index(['spec','x']);o=[]
    for x in N:
        o+=[N[x]+' & '+' & '.join(f(z.b.get((k,x),np.nan)) for k in sp),' & '+' & '.join(t(z.t[(k,x)]) if (k,x) in z.index else '' for k in sp)]
    return o
W('crash',reg('crash',SP));W('jump',[a+' & '+b.split(' & ',1)[1] for a,b in zip(reg('jump',SP),reg('adj',['raw','ctl']))])
q=T('sub');NN={'all':'All coins, full sample','pre':'All coins, 2020--2023','post':'All coins, 2024--2026','old post':'Listed before 2024, 2024--2026','new post':'Listed from 2024, 2024--2026','same pre':'Same 228 coins, 2020--2023','same post':'Same 228 coins, 2024--2026','8h pre':'Eight-hour settlement, 2020--2023','8h post':'Eight-hour settlement, 2024--2026','strict pre':'Above default rate, 2020--2023','strict post':'Above default rate, 2024--2026',**{str(y):str(y) for y in range(2021,2027)}}
def subt(y,keys):
    z=q[q.y==y].set_index('sample').loc[keys];return [' & '.join([NN[k],f(r.obs,0),f(r.n_all,0),f(r.r_lo),f(r.r_mid),f(r.r_hi),f(r.b_lo)+' '+t(r.t_lo),f(r.b_hi)+' '+t(r.t_hi),f(r.or_lo)+' '+t(r.ort_lo),f(r.or_hi)+' '+t(r.ort_hi)]) for k,r in z.iterrows()]
A=['pre','post'];B=['old post','new post'];C=['same pre','same post','8h pre','8h post','strict pre','strict post'];mid=lambda s:rf'\multicolumn{{10}}{{l}}{{\textit{{{s}}}}} \\'
full=lambda y:[mid('All coins')]+subt(y,A)+[r'\addlinespace '+mid('By listing date')]+subt(y,B)+[r'\addlinespace '+mid('Other cuts')]+subt(y,C)
W('sub',full('crash'));W('subjump',full('jump'));W('year',subt('crash',[str(y) for y in range(2021,2027)]))
i=T('inter');I=[('period','2024--2026 minus 2020--2023, all coins'),('strict period','Same, high group only above the default rate'),('same coins period','Same, 228 coins present in both periods'),('8h period','Same, contracts with eight-hour settlement'),('new vs old, post','New minus old coins, 2024--2026')]
def ii(y,k,x):r=i[(i.test==k)&(i.y==y)&(i.x==x)].iloc[0];return f(r.b)+' '+t(r.t)+' & '+f(r['or'])+' '+t(r['ort'])
W('inter',[n+' & '+' & '.join([ii('crash',k,'loP'),ii('crash',k,'hiP'),ii('jump',k,'hiP')]) for k,n in I])
u=T('universe');W('universe',[' & '.join([r.u.replace('(thirds)','')+(r'\,\textsuperscript{a}' if 'thirds' in r.u else ''),f(r.obs,0),f(r.nc,0),f(r.r_lo),f(r.r_mid),f(r.r_hi),f(r.b_lo),t(r.t_lo),f(r.b_hi),t(r.t_hi)]) for r in u.itertuples()])
b=T('btceth').set_index(['coin','period','y']);o=[]
for c in('BTC','ETH'):
    for p,n in(('2020-01 to 2022-01','Jan.\\ 2020--Jan.\\ 2022'),('2022-02 to 2026-08','Feb.\\ 2022--Aug.\\ 2026'),('Full','Full sample')): r=b.loc[(c,p)];o.append(' & '.join([c if p[:4]=='2020' else '',n,f(r.fund.iloc[0],1),f(r.n.iloc[0],0)]+[x for k in('skew','worst day','return') for x in(f(r.b[k]),t(r.t[k]))]))
W('btceth',o)
c=T('carry');o=[];c=c[c.tc==5]
for k,(p,z) in enumerate(c.groupby('port',sort=False)):
    o.append((r'\addlinespace ' if k else '')+rf'\multicolumn{{9}}{{l}}{{\textit{{{p.replace('%',chr(92)+'%')}}}}} \\')
    for r in z.itertuples(): o.append(' & '.join([r'\quad '+r.period.replace('Full','Full sample').replace('-','--'),f(r.fund,1)+' '+t(r.ft),f(r.price,1)+' '+t(r.pt),f(r.cost,1),f(r.net,1)+' '+t(r.t),f(r.vol,1),f(r.sr),f(r.dd,1),f(r.beta)+' '+t(r.bt)]))
W('carry',o)
r=T('robust');P=lambda c:r.pivot(index='variant',columns='period',values=c);vs=list(dict.fromkeys(r.variant));bh,th,bl,tl=P('b_hi'),P('t_hi'),P('b_lo'),P('t_lo')
W('robust',[v.replace('%',r'\%').replace('$',r'\$').replace('+/-',r'$\pm$').replace('below -','below $-$')+' & '+' & '.join(f(B[p][v])+' '+t(X[p][v]) for B,X in((bh,th),(bl,tl)) for p in('all','pre','post')) for v in vs])
k=T('cases');n={'LUNA':'Terra (LUNA)','ANC':'Anchor (ANC)','DOGE':'Dogecoin (DOGE)'};W('cases',[' & '.join([{'lo':'Low','hi':'High'}[x.g],x.s[:-4],pd.Timestamp(x.w).strftime('%b.~%-d, %Y').replace('May.','May'),f(x.adv/1e6,0),f(x.fund,0),f(x.ret,1),f(x.adj,1)]) for x in k.itertuples()])
# every coin in the sample, by first year of trading on Binance futures
D=load();d=pd.read_pickle(RAW+'main_panel.pkl');z=d.groupby('s').agg(weeks=('w','size'),crashes=('crash','sum'),jumps=('jump','sum'),weeks_high_funding=('hi','sum'),weeks_low_funding=('lo','sum'),median_funding=('fund','median')).reset_index()
z.insert(0,'coin',z.s.str[:-4]);z.insert(2,'first_day',z.s.map(D['first']).dt.date);z.insert(3,'last_day',z.s.map(D['last']).dt.date);z.insert(4,'delisted',z.s.map(D['last'])<pd.Timestamp('2026-08-31'))
z=z.rename(columns={'s':'contract'});z[z.columns[5:10]]=z[z.columns[5:10]].astype(int);z['median_funding']=z.median_funding.round(2);z.to_csv(ROOT+'tables/coin_list.csv',index=False,encoding='utf-8-sig')
cj=lambda c:c if c.isascii() else r'\begin{CJK}{UTF8}{gbsn}'+c+r'\end{CJK}'
z['tex']=[cj(c)+(r'\rlap{*}' if x else '') for c,x in zip(z.coin,z.delisted)];o=[];n=7
for y,e in z.groupby(pd.to_datetime(z.first_day).dt.year):
    v=list(e.sort_values('coin').tex);o.append((r'\addlinespace ' if o else '')+rf'\multicolumn{{{n}}}{{l}}{{\textit{{{y} ({len(v)} coins)}}}} \\*')
    o+=[' & '.join(v[i:i+n]+['']*(n-len(v[i:i+n]))) for i in range(0,len(v),n)]
W('coins',o);print(len(z),z.delisted.sum(),z.crashes.sum())
