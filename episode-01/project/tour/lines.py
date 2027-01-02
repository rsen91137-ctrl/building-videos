"""the script, read from tour-script.md: parts -> rows (who, English, Chinese, time in the recording if the row names one). who is 'me', 'fr', 'vi' (the villager), 'both' or '' for what happens in the picture"""
import re,os
MD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tour-script.md')
WHO={'我':'me','他':'fr','村民':'vi','两人':'both','':''}
T=r'\b(\d{1,2}):(\d\d(?:\.\d)?)\b'
sec=lambda m,s:int(m)*60+float(s)
def clean(t):return re.sub(r'\s+',' ',re.sub(r'\*+','',t)).strip()
def speak(t):
    """seconds the line takes to say: about three words a second, a breath for every stop, longer for ..."""
    if '【' in t:return 2.6
    u=re.sub(r'\(.*?\)','',t);w=len(re.findall(r"[A-Za-z0-9'’-]+",u));return max(.7,w/2.9+.12*len(re.findall(r'[,.?!]',u.replace('...','')))+.45*u.count('...')+.25)
def read():
    P=[]
    for b in re.split(r'^## (?=\d+ · )',open(MD,encoding='utf8').read(),flags=re.M)[1:]:
        h,_,body=b.partition('\n');n,name=re.match(r'(\d+) · ([^　]+)',h).groups();rows=[]
        for l in body.split('\n'):
            if not l.startswith('|'):continue
            c=[x.strip() for x in l.strip().strip('|').split('|')]
            if len(c)<2 or c[0] in('谁','---'):continue
            w=WHO.get(c[0])
            if w is None:continue
            en,zh=re.sub(r'(\d+:\d\d(?:\.\d)?)[–-]\d+:\d\d(?:\.\d)?',r'\1',c[1]),c[2] if len(c)>2 else '';m=list(re.finditer(T,en))
            if w=='both' or not w:rows.append((w,clean(en),zh,sec(*m[0].groups()) if m else None));continue
            if not m:rows.append((w,clean(en),zh,None));continue
            # '22:38.2　Get out of my bar. 22:39.5　Road House!' : one row for every time
            for k,a in enumerate(m):
                x=en[a.end():m[k+1].start() if k+1<len(m) else len(en)];x=clean(re.sub(r'[一-鿿，。、（）]+','',x))
                if x:rows.append((w,x,zh if k==0 else '',sec(*a.groups())))
        P.append(dict(n=int(n),name=name.strip(),rows=rows))
    return P
if __name__=='__main__':
    for p in read():
        print(f"## {p['n']} {p['name']}  {sum(speak(r[1])+.25 for r in p['rows'] if r[0] in('me','fr','vi')):.0f} s of talk")
        for r in p['rows']:print('  ',r[0] or '--',r[1][:80],r[3] if r[3] else '')
