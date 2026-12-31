import urllib.request,re,urllib.parse,sys
B="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
def ls(p):
    out=[];mk=''
    while True:
        x=urllib.request.urlopen(f"{B}?delimiter=/&prefix={urllib.parse.quote(p)}&marker={urllib.parse.quote(mk)}",timeout=60).read().decode()
        out+=re.findall(r'<CommonPrefixes><Prefix>(.*?)</Prefix>',x)+re.findall(r'<Key>(.*?)</Key>',x)
        m=re.search(r'<NextMarker>(.*?)</NextMarker>',x)
        if '<IsTruncated>true' not in x: return out
        mk=m.group(1)
if __name__=='__main__':
    a=[s.split('/')[-2] for s in ls('data/futures/um/monthly/fundingRate/')];print(len(a));u=[s for s in a if s.endswith('USDT')];print(len(u));print(u[:20],[s for s in u if 'LUNA' in s or 'FTT' in s])
    k=ls('data/futures/um/monthly/fundingRate/LUNAUSDT/');print(len(k),k[0],k[-1]);print(len(ls('data/futures/um/monthly/klines/LUNAUSDT/1d/')))
