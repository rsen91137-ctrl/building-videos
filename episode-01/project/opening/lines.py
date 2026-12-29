# the spoken lines, one language per film. [ ] = coloured key word. Change the text only: size, timing and sounds follow.
TEXT={
'zh':dict(ask=['如果在[生存模式]里，','你会把[家]建在[哪？]'],cave='挖个[山洞]？',jungle='爬上[丛林大树]？',village=['还是……','直接住[村民家？]'],end='……当我没说。'),
'en':dict(ask=['Where would you','build your [base?]'],cave='Dig into a [cave?]',jungle='Climb up in the [jungle?]',village=['Or...',"just steal a [villager's house?]"],end='...Never mind.')}
def parse(m):
    t='';k=[];on=False
    for c in m:
        if c in '[]':on=c=='[';continue
        t+=c;k.append(on)
    return t,k
def units(t,lang):
    """which pop-up step every character belongs to: one per character in Chinese, one per word in English"""
    if lang=='zh':return list(range(len(t)))
    n=0;o=[]
    for c in t:o.append(n);n+=c==' '
    return o
def spread(u,a,b):
    n=max(u)+1;return [a+(b-a)*x/max(1,n-1) for x in u]
def times(lang):
    """frame at which every character of every line appears (30 fps); windows are fixed by the picture"""
    X=TEXT[lang];o={}
    q=[parse(m)[0] for m in X['ask']];o['ask']=[spread(units(q[0],lang),9,26),spread(units(q[1],lang),31,47)]
    o['cave']=spread(units(parse(X['cave'])[0],lang),92,103);o['jungle']=spread(units(parse(X['jungle'])[0],lang),212,226)
    a=parse(X['village'][0])[0];d=[j for j,c in enumerate(a) if c in '.…'];w=[j for j in range(len(a)) if j not in d];T=[0]*len(a)
    for n,j in enumerate(w):T[j]=331+2*n if lang=='zh' else 331
    for n,j in enumerate(d):T[j]=336+n*8/max(1,len(d)-1 or 1)
    o['village']=[T,[348]*len(parse(X['village'][1])[0])]
    e=parse(X['end'])[0];o['end']=spread(list(range(len(e))),459,479);return o
def beats(L):return sorted(set(round(x,2) for x in L))
