from lib import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
plt.rcParams.update({'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':10.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888','axes.linewidth':.7,'xtick.color':'#444','ytick.color':'#444','axes.grid':True,'axes.grid.axis':'y','grid.color':'#e6e6e6','grid.linewidth':.6,'axes.axisbelow':True,'legend.frameon':False,'lines.linewidth':1.8,'savefig.bbox':'tight','pdf.fonttype':42})
LO,HI,MID,INK='#257de0','#f47230','#8a8a8a','#222';COL=dict(lo=LO,mid=MID,hi=HI);NM=dict(lo='Low funding',mid='Middle 80%',hi='High funding')
T=lambda n:pd.read_csv(ROOT+f'tables/{n}.csv');D=load();d=pd.read_pickle(RAW+'main_panel.pkl')
def save(n):plt.savefig(ROOT+f'figures/{n}.pdf');plt.savefig(ROOT+f'figures/{n}.png',dpi=130);plt.close()
panelt=lambda a,t:a.set_title(t,loc='left',fontsize=10.5,color=INK)
# 1 distribution
f,a=plt.subplots(figsize=(6.5,3));x=d.fund.clip(-100,100);b=np.arange(-100,101,2.5)
a.hist([x[d[g]==1] for g in('mid','lo','hi')],b,stacked=True,color=[MID,LO,HI],label=[NM[g] for g in('mid','lo','hi')],weights=[np.full(int(d[g].sum()),100/len(d)) for g in('mid','lo','hi')])
a.set_xlabel('Seven-day average funding rate (percent a year)');a.set_ylabel('Share of coin-weeks (percent)');a.legend(loc='upper left');a.annotate('Default rate,\n10.95% a year',(12.5,a.get_ylim()[1]*.8),(38,a.get_ylim()[1]*.72),arrowprops=dict(arrowstyle='-',color='#777',lw=.7),fontsize=9.5);save('fig01_funding_distribution')
# 2 high and low funding over time
f,a=plt.subplots(figsize=(6.5,3.1))
for g in('hi','mid','lo'):s=d[d[g]==1].groupby('w').fund.median().rolling(4,min_periods=1).mean();a.plot(s,color=COL[g],label=NM[g])
a.set_yscale('symlog',linthresh=20);a.set_yticks([-1000,-100,-20,0,20,100]);a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:,.0f}'));a.axhline(0,color='#777',lw=.7);a.set_ylabel('Median funding (percent a year)');a.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.14));save('fig02_funding_over_time')
# 3 universe growth
f,a=plt.subplots(1,2,figsize=(6.5,2.8));o=d[d.new==0].groupby('w').size();n=d[d.new==1].groupby('w').size().reindex(o.index).fillna(0)
a[0].fill_between(o.index,0,o,color='#b9b9b9',lw=0);a[0].fill_between(o.index,o,o+n,color='#6a4ce2',lw=0);panelt(a[0],'Panel A. Coins in the sample');a[0].text(pd.Timestamp('2022-01-01'),45,'Listed before 2024',fontsize=9.5);a[0].text(pd.Timestamp('2021-05-20'),300,'Listed from 2024',fontsize=9.5,color=INK);a[0].set_ylabel('Number of coins')
h=d[d.hi==1].groupby(d.w.dt.year).new.mean()*100;l=d[d.lo==1].groupby(d.w.dt.year).new.mean()*100;x=np.arange(len(h));a[1].bar(x-.19,l,.36,color=LO,label='Low funding');a[1].bar(x+.19,h,.36,color=HI,label='High funding');a[1].set_xticks(x,h.index);a[1].set_ylabel('Percent');panelt(a[1],'Panel B. Share of new coins by group');a[1].legend(loc='upper left',fontsize=9.5);a[0].xaxis.set_major_locator(matplotlib.dates.YearLocator());a[0].xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'));a[0].tick_params(axis='x',labelsize=9);a[1].tick_params(axis='x',labelsize=9);plt.tight_layout();save('fig03_new_coins')
# 4 deciles
q=T('deciles');f,a=plt.subplots(1,2,figsize=(6.5,2.9))
for ax,y,s,t in((a[0],'crash','cse','Panel A. Crash (25 points below median)'),(a[1],'jump','jse','Panel B. Jump (25 points above median)')):
    ax.bar(q.dec,q[y],.78,color=[LO]+[MID]*8+[HI]);ax.errorbar(q.dec,q[y],1.96*q[s],fmt='none',ecolor='#333',lw=.9,capsize=2);ax.set_xticks(range(1,11));ax.set_xlabel('Funding decile (1 = lowest)');panelt(ax,t)
a[0].set_ylabel('Percent of weeks');plt.tight_layout();save('fig04_deciles')
# 5 tails
f,a=plt.subplots(1,2,figsize=(6.5,2.9),sharey=True);g_=np.arange(10,91,1)
for g in('lo','mid','hi'):
    z=d[d[g]==1].adj.values;a[0].plot(g_,[100*(z<=-t).mean() for t in g_],color=COL[g],label=NM[g]);a[1].plot(g_,[100*(z>=t).mean() for t in g_],color=COL[g],label=NM[g])
for ax,t,xl in((a[0],'Panel A. Falls','Fall below the median coin (points)'),(a[1],'Panel B. Rises','Rise above the median coin (points)')):ax.set_yscale('log');ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}'));panelt(ax,t);ax.set_xlabel(xl)
a[0].set_ylim(.004,40);a[0].set_ylabel('Percent of weeks (log scale)');a[0].legend(fontsize=9.5);plt.tight_layout();save('fig05_tails')
# 6 spec coefplot
m=T('main');f,a=plt.subplots(1,2,figsize=(6.5,2.9),sharey=True);sp=[('raw','Week effects only'),('ctl','+ controls'),('volcell','Within volatility group'),('coin','+ controls and coin effects')]
for ax,y,t in((a[0],'crash','Panel A. Crash'),(a[1],'jump','Panel B. Jump')):
    for g,o in(('lo',.13),('hi',-.13)):
        z=m[(m.y==y)&(m.x==g)].set_index('spec');yy=np.array([3-i+o for i in range(4)]);b=z.loc[[s for s,_ in sp]];ax.errorbar(b.b,yy,xerr=1.96*b.se,fmt='o',color=COL[g],ms=5.5,lw=1.4,label=NM[g])
        for u,v,s_,t_ in zip(b.b,yy,b.se,b.t):ax.text(u+1.96*s_+.12,v,f't = {t_:.1f}',va='center',fontsize=8,color='#444')
    ax.axvline(0,color='#555',lw=.8);ax.set_yticks(range(3,-1,-1),[n for _,n in sp]);ax.grid(axis='x');ax.grid(axis='y',visible=False);panelt(ax,t);ax.set_xlabel('Extra probability (points)');ax.set_xlim(-1.4,5.6 if y=='jump' else 4.3)
h,l=a[0].get_legend_handles_labels();f.legend(h,l,ncol=2,loc='upper center',bbox_to_anchor=(.6,1.06));plt.tight_layout();save('fig06_specifications')
# 7 horizon
q=T('horizon');f,a=plt.subplots(1,2,figsize=(6.5,2.8))
for ax,y,s,t in((a[0],'crash','cse','Panel A. Crash'),(a[1],'jump','jse','Panel B. Jump')):
    for g in('lo','mid','hi'):z=q[q.g==g];ax.plot(z.h,z[y],color=COL[g],label=NM[g]);ax.fill_between(z.h,z[y]-1.96*z[s],z[y]+1.96*z[s],color=COL[g],alpha=.15,lw=0)
    panelt(ax,t);ax.set_xlabel('Days after funding is measured');ax.set_xticks([1,7,14,21,28])
a[0].set_ylabel('Percent of coin-weeks');a[0].legend(fontsize=9.5);plt.tight_layout();save('fig07_horizon')
# 8 event study
q=T('event');f,a=plt.subplots(1,2,figsize=(6.5,2.8))
for g in('lo','hi'):
    z=q[q.g==g];a[0].plot(z.k,z.fund,color=COL[g],label=NM[g]);a[1].plot(z.k,z.price,color=COL[g]);a[1].fill_between(z.k,z.p25,z.p75,color=COL[g],alpha=.13,lw=0)
for ax in a:ax.axvline(0,color='#555',lw=.8,ls=':');ax.set_xlabel('Days from the ranking Sunday');ax.set_xticks([-28,-14,0,7,14])
a[0].axhline(0,color='#555',lw=.7);panelt(a[0],'Panel A. Median daily funding (% a year)');panelt(a[1],'Panel B. Price (ranking Sunday = 100)');a[0].legend(fontsize=9.5,loc='lower left');plt.tight_layout();save('fig08_event_study')
# 9 cases (rule: largest crash per group and period, volume >= $20m)
cs=[('LUNAUSDT','2022-05-08','lo','Terra (LUNA)'),('ARIAUSDT','2026-04-12','lo','ARIA'),('ALPHAUSDT','2021-02-07','hi','Alpha (ALPHA)'),('SIRENUSDT','2026-06-07','hi','Siren (SIREN)')]
f,a=plt.subplots(2,4,figsize=(7.2,3.7),sharex='col',gridspec_kw=dict(height_ratios=[1.5,1]))
for j,(s,w,g,n) in enumerate(cs):
    w=pd.Timestamp(w);r=slice(w-pd.Timedelta(days=28),min(w+pd.Timedelta(days=10),D['last'][s]));p=D['c'][s][r];a[0,j].plot((p.index-w).days,100*p/p[w],color=INK,lw=1.5);x=D['f'][s][r]*36500;a[1,j].bar((x.index-w).days,x,1,color=COL[g])
    for i in(0,1):a[i,j].axvline(0,color='#555',lw=.8,ls=':');a[i,j].tick_params(labelsize=8.5)
    a[0,j].set_title(f'{n}\n{w:%d %b %Y}',fontsize=9.5);a[1,j].axhline(0,color='#555',lw=.6);a[1,j].set_xticks([-28,-14,0,10]);a[0,j].set_ylim(0)
a[0,0].set_ylabel('Price (day 0 = 100)');a[1,0].set_ylabel('Funding (% a year)');f.supxlabel('Days from the ranking Sunday',fontsize=10);plt.tight_layout(pad=.5);save('fig09_cases')
# 10 by year
q=T('sub');q=q[(q.y=='crash')&q['sample'].isin([str(y) for y in range(2021,2027)])];f,a=plt.subplots(1,2,figsize=(6.5,2.8),gridspec_kw=dict(width_ratios=[1.35,1]));x=np.arange(6)
for i,g in enumerate(('lo','mid','hi')):a[0].bar(x+(i-1)*.27,q['r_'+g],.25,color=COL[g],label=NM[g])
a[0].set_xticks(x,q['sample']);a[0].set_ylabel('Percent of weeks with a crash');panelt(a[0],'Panel A. Crash rate');a[0].legend(fontsize=9.5)
a[1].errorbar(x,q.or_hi,yerr=[q.or_hi-q.orlo_hi,q.orhi_hi-q.or_hi],fmt='o',color=HI,ms=5.5,lw=1.4);a[1].axhline(1,color='#555',lw=.8);a[1].set_yscale('log');a[1].set_yticks([.5,1,2,5,10],['0.5','1','2','5','10']);a[1].minorticks_off();a[1].set_xticks(x,q['sample']);panelt(a[1],'Panel B. Odds ratio, high funding');a[1].set_xlim(-.5,5.5);[ax.tick_params(axis='x',labelsize=9) for ax in a];plt.tight_layout();save('fig10_by_year')
# 11 new vs old
q=T('sub');q=q[q.y=='crash'].set_index('sample');f,a=plt.subplots(figsize=(6.2,2.9));L=[('pre','All coins\n2020–2023'),('old post','Listed before 2024\n2024–2026'),('new post','Listed from 2024\n2024–2026')]
for i,g in enumerate(('lo','mid','hi')):
    y=[q.loc[k,'r_'+g] for k,_ in L];e=[1.96*q.loc[k,'se_'+g] for k,_ in L];xx=np.arange(3)+(i-1)*.27;a.bar(xx,y,.25,color=COL[g],label=NM[g]);a.errorbar(xx,y,e,fmt='none',ecolor='#333',lw=.9,capsize=2);[a.text(u,v+w+.12,f'{v:.1f}',ha='center',fontsize=9,color='#333') for u,v,w in zip(xx,y,e)]
a.set_xticks(range(3),[n for _,n in L]);a.set_ylabel('Percent of weeks with a crash');a.legend(loc='upper left');save('fig11_new_old')
# 12 robustness
R=T('robust');v=list(dict.fromkeys(R.variant))[::-1];f,a=plt.subplots(1,2,figsize=(6.9,7.6),sharey=True)
for ax,k,t in((a[0],'t_hi','Panel A. High funding'),(a[1],'t_lo','Panel B. Low funding')):
    for p,mk,c,n in(('pre','o','#9a9a9a','2020–2023'),('post','s','#6a4ce2','2024–2026'),('all','D',INK,'Full sample')):z=R[R.period==p].set_index('variant').loc[v];ax.plot(z[k],range(len(v)),mk,color=c,ms=4.5,label=n,mfc='white' if p=='pre' else c)
    ax.axvline(1.96,color='#c33',lw=.9,ls='--');ax.axvline(0,color='#555',lw=.7);ax.set_yticks(range(len(v)),v,fontsize=8.5);ax.grid(axis='y');ax.set_ylim(-.8,len(v)-.2);ax.set_xlabel('t-statistic');panelt(ax,t)
h,l=a[0].get_legend_handles_labels();f.legend(h,l,ncol=3,loc='upper center',bbox_to_anchor=(.62,1.02));plt.tight_layout();save('fig12_robustness')
# 13 universe
U=T('universe');f,a=plt.subplots(figsize=(6.4,3));yy=np.arange(len(U))[::-1]
for g,o in(('lo',.14),('hi',-.14)):a.errorbar(U['b_'+g],yy+o,xerr=1.96*U['se_'+g],fmt='o',color=COL[g],ms=5.5,lw=1.4,label=NM[g]);[a.text(b+1.96*s+.06,y+o,f't = {t:.1f}',va='center',fontsize=8.5,color='#444') for b,s,y,t in zip(U['b_'+g],U['se_'+g],yy,U['t_'+g])]
a.axvline(0,color='#555',lw=.8);a.set_yticks(yy,[f'{u} ({n:,} crashes)' if n!=1 else u for u,n in zip(U.u,U.nc)]);a.grid(axis='x');a.grid(axis='y',visible=False);a.set_xlabel('Extra crash probability (points)');a.legend(loc='lower right');save('fig13_universe')
# 14 carry
f,a=plt.subplots(1,2,figsize=(6.5,2.9));N=['12 coins, thirds','All coins, thirds','All coins, top/bottom 10%'];K=['#257de0','#00b894','#f47230']
for i in range(3):
    c=pd.read_csv(ROOT+f'tables/carry_{i}.csv',index_col=0,parse_dates=True);a[0].plot((1+c.net).cumprod(),color=K[i],lw=1.4,label=N[i])
a[0].set_yscale('log');a[0].yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}'));a[0].yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter());a[0].set_yticks([.2,.5,1,2,5,10]);panelt(a[0],'Panel A. Value of $1, net of costs');a[0].legend(fontsize=8.5,loc='lower right');a[0].set_ylim(.15,11)
c=pd.read_csv(ROOT+'tables/carry_2.csv',index_col=0,parse_dates=True)
a[1].plot(100*c.funding.cumsum(),color='#6a4ce2',lw=1.4,label='Funding received');a[1].plot(100*c.price.cumsum(),color='#ec4647',lw=1.4,label='Price changes');a[1].axhline(0,color='#555',lw=.7);panelt(a[1],'Panel B. Top/bottom 10%, cumulative %');a[1].legend(fontsize=8.5,loc='lower left')
for x in a:x.xaxis.set_major_locator(matplotlib.dates.YearLocator());x.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%Y'));x.tick_params(axis='x',labelsize=8.5)
plt.tight_layout();save('fig14_carry')
