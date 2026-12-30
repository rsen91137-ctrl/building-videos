# after a change of CL in script.py: which places in the other files still speak of clips that are gone? names.py -> file:line  name ; nothing listed = nothing to do
# (without it Python stops at the first one only.) Clips of the script that nobody mentions are fine: they are plain pictures of the recording.
import re,os,sys;V=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,V)
s=open(V+'script.py').read();CL=set(re.findall(r"^\('(\w+)',\(|\),\('(\w+)',\(",s,re.M));CL={x for t in CL for x in t if x}
L=[]
for f in('script.py','comp.py','caps.py','cards.py','calm.py','perf.py','snd.py'):
    for k,l in enumerate(open(V+f).read().split('\n'),1):
        l=l.split(' # ')[0];q=set(re.findall(r"\b(?:A|Z|at|hit|every|hum)\((?:n,)?'(\w+)'",l))|set(re.findall(r"\bn(?:==|!=)'(\w+)'",l))
        for g in re.findall(r"\bn (?:not )?in ?\(([^)]*)\)",l)+re.findall(r"^PUNCH=\(([^)]*)\)",l)+re.findall(r"^NIGHT_=\((.*)\)",l)+re.findall(r"^(?:VOL|WALKS|HEARD)=\{(.*)",l)+re.findall(r"^CUT=\{(.*)\}",l):
            q|=set(re.findall(r"'(\w+)'(?=[,:)]|$)",g))-{'grass','stone','chop','build','fade','page','pull','pullR','shatter'}
        if f=='script.py':q|=set(re.findall(r"^\('(?:me|fr|na)', *'(\w+)'",l))
        if f=='perf.py':q|={x for t in re.findall(r"\('(\w+)','(\w+)','\w+'\)",l) for x in t}|{x for t in re.findall(r"\('(\w+)','(\w+)'\)",l) for x in t}
        L+=[(f,k,x) for x in sorted(q-CL-{'me','fr','AM2','AF2'})]
for f,k,x in L:print(f'{f}:{k}  {x}')
print(len(CL),'clips,',len(L),'places to look at')
