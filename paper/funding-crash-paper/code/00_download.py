import os,io,zipfile,urllib.request,urllib.parse,time
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/data/'
from s3ls import ls
from concurrent.futures import ThreadPoolExecutor as T
import pandas as pd
H="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/"
R='data/futures/um/monthly/'
syms=[s.split('/')[-2] for s in ls(R+'fundingRate/')];syms=[s for s in syms if s.endswith('USDT')]
def rt(f,*a):
    for i in range(6):
        try:return f(*a)
        except Exception as e:err=e;time.sleep(1+2*i)
    raise err
def files(p): return [k for k in rt(ls,p) if k.endswith('.zip') and k[-11:-4]<='2026-08']
def get(k):
    b=rt(lambda:urllib.request.urlopen(H+urllib.parse.quote(k),timeout=60).read())
    z=zipfile.ZipFile(io.BytesIO(b));d=pd.read_csv(z.open(z.namelist()[0]),header=None,low_memory=False)
    if pd.isna(pd.to_numeric(d.iloc[0,0],errors='coerce')): d=d.iloc[1:]
    d=d.apply(pd.to_numeric,errors='coerce');s=k.split('/')[5]
    t=d[0].where(d[0]<1e14,d[0]/1000);day=pd.to_datetime(t,unit='ms').dt.normalize()
    if 'fundingRate' in k: return pd.DataFrame({'sym':s,'day':day,'f':d.iloc[:,-1]}).groupby(['sym','day'],as_index=False).agg(f=('f','sum'),nf=('f','size'))
    return pd.DataFrame({'sym':s,'day':day,'high':d[2],'low':d[3],'close':d[4],'qv':d[7]})
for nm,pat in(('funding',R+'fundingRate/%s/'),('klines',R+'klines/%s/1d/')):
    with T(48) as ex:
        fl=[k for x in ex.map(lambda s:files(pat%s),syms) for k in x];print(nm,len(fl),flush=True)
        o=list(ex.map(get,fl))
    d=pd.concat(o,ignore_index=True).drop_duplicates(['sym','day'],keep='last');d.to_csv(OUT+f'{nm}.csv.xz',index=False);print(nm,d.shape,d.sym.nunique(),d.day.min(),d.day.max(),flush=True)
