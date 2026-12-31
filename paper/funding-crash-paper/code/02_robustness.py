from lib import *
from concurrent.futures import ProcessPoolExecutor as PE
D=load();X=['lo','hi']+CTL
V=[('Baseline',{})]+[(f'Threshold {t} points',dict(th=t)) for t in(15,20,30,40,50)]+[(f'Raw return below -{t}%',dict(kind='raw',th=t)) for t in(25,40)]+[(f'{t} own standard deviations',dict(kind='z',th=t)) for t in(2,2.5,3)]+[(f'Worst {t}% of coins that week',dict(kind='pct',th=t)) for t in(1,5)]+[('Intraweek low below -30%',dict(kind='low',th=30))]
V+=[(f'Horizon {h} day{"s"*(h>1)}, 25 points',dict(h=h)) for h in(1,3,14,28)]+[(f'Horizon {h} day{"s"*(h>1)}, scaled threshold',dict(h=h,th=25*(h/7)**.5)) for h in(1,3,14,28)]
V+=[(f'Volume at least ${a} million',dict(adv=a*1e6)) for a in(1,20,50,100)]+[(f'{n} most traded coins',dict(top=n)) for n in(50,100)]+[('Listed at least 180 days',dict(age=180)),('Listed at least 365 days',dict(age=365)),('Drop coins delisted within 30 days',dict(nodel=True))]
V+=[('Extreme groups: 5%',dict(cut=.05)),('Extreme groups: 20%',dict(cut=.2)),('Extreme groups: one third',dict(cut=1/3)),('Funding beyond +/-50% a year',dict(absf=50)),('Funding beyond +/-100% a year',dict(absf=100))]+[(f'Funding averaged over {l} day{"s"*(l>1)}',dict(lb=l)) for l in(1,3,30)]
def run(a):
    d=panel(D,**a[1]);o=[]
    for p,e in(('all',d),('pre',d[d.post==0]),('post',d[d.post==1])):
        q=dict(variant=a[0],period=p,obs=len(e),nc=int(e.crash.sum()));
        for z in('lo','mid','hi'):q['r_'+z]=rate(e,z)[0]
        l=lpm(e,'crash',X)
        for z in('lo','hi'):q['b_'+z],q['t_'+z]=l.loc[z,'b'],l.loc[z,'t']
        if a[1].get('kind')!='low': j=lpm(e,'jump',X);q['j_hi'],q['jt_hi'],q['j_lo'],q['jt_lo']=j.loc['hi','b'],j.loc['hi','t'],j.loc['lo','b'],j.loc['lo','t']
        o.append(q)
    return o
if __name__=='__main__':
    with PE(4) as ex:R=pd.DataFrame([x for y in ex.map(run,V) for x in y])
    R.to_csv(ROOT+'tables/robust.csv',index=False)
    for p,g in R.groupby('period'):print(p,len(g),{c:(int((g[c]>1.96).sum()),int((g[c]<-1.96).sum())) for c in('t_hi','t_lo','jt_hi','jt_lo')})
