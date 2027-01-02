"""every line of the script spoken: both in the voices that were chosen.
python3 voices.py [me|fr] [parts] : makes what is missing, one request every 10 s (small accounts are allowed 6 a minute). voice/PP_KK_who.wav + the words it was made from ; a line that changed is made again.
The key for api.replicate.com is added on the way out; none stands here. No real person's recording goes in: both voices are presets, told how to play the line."""
import sys,os,re,json,time,subprocess,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lines import read
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/voice/';MODEL='google/gemini-3.8-flash-tts'
WHO={'me':('Puck','Bright, bouncy, mischievous young man who cannot sit still; talks fast, like a popular video creator playing a game with his best friend. Spontaneous, not reading.'),
'fr':('Schedar','Dry, calm young man with a low, relaxed voice, chatting with his best friend. Understated humour and a hint of a smile. Natural conversational melody, not monotone: questions rise, the important word gets a little push. Stays low and easy-going. Friendly, never threatening.')}
# how the line is played, in the order of the script ; a text after '=' is spoken instead of the script's own
D={0:['like a presenter coming back from a break','flat correction','leaning in, about to gossip','building up, proud of every disaster','slow, puzzled','outraged laugh'],
1:['like a bored ride operator','amazed, childlike','jealous, then sorry for himself','patient','defensive','deadly dry','indignant'],
2:['firm, slow','scoffing, far too confident','silence','sulking, solemn oath','=YOUR hole. <short pause>|deadpan correction, every word clear, the H of hole well heard','starts a solemn oath, breaks off, offended'],
3:['overwhelmed, looking up','dry','backing away, serious','remembering with regret','sales pitch losing its confidence','','desperate last offer, shouting'],
4:['disbelief','a little proud','=OW! Ow! Your salad\'s bitin\' me!|yelps of pain, then accusing','dry','cheerful to a waiter; then muttering','unsure, quiet','dry','indignant','dry','repeating it, trying to understand','','offended customer','looking around, innocent','small, a bit hurt'],
5:['impressed, sly','inviting','wise, suspicious','curious','matter of fact','panic','tired','curious','dry','suspicious','dry','very quiet, existential dread','dry','=OW! Ow! You got salad in the livin\' room?!|yelps of pain, then outraged','dry','shouting, hurt'],
6:['tour guide','careful, worried','calm, a little menacing','pleased, remembering','warning','obviously lying','=<laugh> Heh-heh-heh-heh-heh! Best day of my life!|fast nasal giggling, pure joy','slow, worried','cheerful','very slow','delighted'],
7:['surprised, suspicious','','huge relief'],
8:['admiring','proud','very interested, slowly','too quick','teasing, sure of it','stern'],
9:['offended for the first one','quiet pride','proud; then fond, as of a pet','eager','sarcastic, standing where he should not','stern','outraged, pointing out the obvious','stern','=What about now? Heh-heh-heh-heh!|cheeky, teasing, then a fast nasal giggle','one clipped word, a punch lands','one clipped word, a punch lands','one clipped word, a punch lands','one clipped word, final','=<breath> ...Whoa. <short pause> That was so Road House.|lying on the floor, dazed, full of admiration','flat, puzzled','sneaky, muttering','straight-faced, obviously lying','honestly curious, a bit jealous','proud, technical','worried','completely calm','cheerful television cook','worried','obvious, happy','slow, worried','mysterious chef','quiet, admitting it','whispering with joy, then shouting'],
10:['delighted','tired','certain','more tired','dreamy, already planning','tired','quiet, shocked','dry','horrified, whispering loudly','=...Ooh. <short pause> Nice chair.|suspicious, then deeply comfortable','=Don\'t you listen to him.|very soft and tender, close to the microphone, as if to a baby'],
11:['tired, good night','far too cheerful, sing-song','waking up slowly in horror','proud father introducing his children','quiet, firm','sad, dignified, to small children'],
12:['reading a sign; then warm, happy','quiet, a little sad','touched, surprised','quiet, sincere','sincere, moved, no joke at all','flat alarm','=I\'m warmin\' it up for him! Heh-heh-heh-heh!|innocent, then a fast nasal giggle','listening for something, suspicious'],
13:['curious','explaining','friendly, waving','tired','slow whisper, frightened'],
14:['reading a gift card aloud, touched','about to cry, breaks off','sudden scream of outrage','calm','outraged, loyal','calm','moral outrage that melts into delight','warning','cheeky, same tone as he used','stern','defensive, caught'],
15:['counting fast, out of breath, then triumph','stops, suspicious','too quick','careful','calm','awed, proud, quiet'],
16:['curious','casual','know-it-all','explaining something cool, calm','suspicious','proud, quiet','awe, shouting','casual','excited child holding up a stick','dry','small, hurt, defending the stick','=You guys want HIM to teach you that? Tell us in the comments.|to the audience, warm, pointing at his friend'],
17:['walking in, breaks off in the middle of a word','=Ohhhh...|quiet long breath of wonder, falling, about one second','a little nervous','lying badly','quiet, full of envy','modest','working it out, humbled','fond, dry','jumping on a bed, claiming it, fast','dry','disbelief, awe','calm','honest, a little sad'],
18:['quick, trying seats, more and more excited','dry','dry, sure of himself'],
19:['curious','flat','=Oh, cool, so where are the swor... OW!|cheerful, cut off by a punch, yelp','flat excuse','tough, low, pleased with himself','tough, louder','honestly asking','tough, much louder','tough bouncer','shouting, heroic','dry','yelp, begging, comic panic','out of breath, beaten, still trying','panting, desperate excuse','=<whispering> How about a little cheat?|whispering to himself, sly, delighted with the idea','suspicious','innocent, hiding something','=SAY HI TO MY MOM!|battle cry','tiny, embarrassed','polite','=Nope.|immediate, small, scared'],
20:['=Hellooooo?|shouting into a huge dark cave','unimpressed','','disbelief','thinking about it','reasonable, quoting a law he made up','=OW! That\'s illegal!|yelp, shocked','battle cry','','flat, without any feeling, like a man reading a word','shocked, betrayed','shouting, falling about','=...So. <short pause> Which floor?|suddenly polite, elevator small talk, out of breath','polite'],
21:['tour guide','impressed','explaining','innocent','calm, dark','hurt, after a pause','mumbling while searching a chest, then a low discovery','reading a label slowly; then innocent','careful, slightly alarmed','working it out, hungry','stern, slow','=OW! Okay, okay! I\'m puttin\' it b...|yelp, giving in, cut off','=...Heh-heh-heh-heh. <short pause> Okay. It\'s a lot.|small guilty giggle, then very quiet','far away, calling','shouting a lie at once','close, suspicious','innocent, too fast'],
22:['curious','matter of fact','slow, uneasy','dry','disbelief','exact, without shame','sneaky, tempted','=OW!|short yelp'],
23:['bluffing, casual','calm warning, cut off','=I could build this in, like, a weekeeeeeend!|bragging, then falling, a long scream going away','far away, calling, a bit surprised','from a bed, smug, as if planned'],
24:['=OW! Ow! It got me again!|yelps, offended','far away, calling','outraged, pointing at a bush','looking at someone running on a spot, concerned','calm','impatient customer','dry waiter','disgusted, then hopeful','looking around, serious, an idea','grand host, delighted','quiet, deeply satisfied'],
25:['admitting it, hating it','dry','last argument','dry','triumph','to the audience, challenging','at once','quick panic; then sly','=OW! I won! OW! I won!|being punched, less sure each time','flat, patient','=Me! OW! ...Mostly me! OW!|being punched, bargaining','=Heh-heh-heh... OW!|giggle cut off by a punch','flat excuse','=Okay! Okay! You w... hey, what\'s that behind you?|giving up, then suddenly sly','honestly puzzled','very low, slow, film hero','=...I won.|tiny, amazed, alone in the wind'],
26:['conspiratorial, to the audience','unimpressed','one breath, stunned','pointing, slowly getting it, quiet wonder','baffled, almost angry with admiration','small, humbled','far away, calling','quiet, respectful','modest','honest','dry','hard to say, sincere','warm, short','embarrassed','small, hopeful','','ashamed','kind, casual','worried','dry','shouting, outraged','flat, without any feeling']}
# act 2 and the opening are finished films: their lines stand at fixed seconds, so they are said quickly. text | how
QUICK=' Quick, he has hardly any time.'
A2=["Step one: wood.|casual tutorial","","I'm borrowing it.|innocent","","...No.|small, guilty","He's got three more corners.|reasonable","Now, iron. I know a guy.|shady, pleased","Can't reach me!|taunting, from up high","This is called strategy.|smug","","WHO...!|shocked shout, cut off","","Zombies don't wear shirts!|outraged","","Hi. Me again.|sheepish","What's wrong with your head?|baffled","","...Fair.|accepting","And your horse?|suspicious","","Fixed it.|pleased","","Aw, he's kinda sweet...|melting","WHY IS HE FLYING?!|panic, screaming","","HOW DO I GET DOWN?!|panic, screaming","","","I hate this village.|sulking","One more log, and I'm leaving.|promising","","...Seems fine.|after a disaster, pretending","I'm moving to a mountain.|dramatic","","Alone.|dramatic, proud","No spears. No flying horses.|dreamy","","No, you can't.|too quick","Don't look down.|to himself, tense","...I looked down.|tiny, terrified","","No. I'm home.|heroic","","It's got potential.|estate agent","Bit dark, though.|admitting","I can't see anything.|nervous","Is this coal?|hopeful","...Coal doesn't blink.|frozen whisper","Fire. Behold.|mock epic","","...Pillars?|jealous, small","Fine. I'll dig bigger.|offended, determined","","How many tables?|suspicious","","Look at that. A room.|very proud","","I'm getting there!|out of breath, annoyed","Okay. Basically a mansion.|panting, proud","","Left a gap. That's the door.|clever","Bet he hasn't got a view.|smug","","This wood belongs to nobody.|innocent","","Door. So it's a house.|proud logic","","Bit of decoration...|artistic","...Nope.|giving up at once","","Now, the kitchen.|television host","Bigger kitchen.|greedy","Need coal. Back in a sec.|casual","...One more.|greedy mutter","...Wait.|slow alarm","When did it get dark?|puzzled","Six ovens. One chef.|proud chef","","That's quite big.|stunned understatement","...Who's coming?|suspicious","","","","Excuse me, ma'am.|polite gentleman to a sheep","Thank you.|polite","","Sorry. Sorry! ...Hungry.|guilty","Home sweet hole.|cosy, proud","","...I don't even have a bed.|sad","","Nowhere.|guilty, high","","...No.|guilty","Borrowing it.|cheerful whisper","Medium rare. Chef's kiss.|food critic","","It's open-plan.|defensive, posh","Bed. <short pause> Fire. <short pause> Meat.|caveman counting his treasures","No way his place beats this.|huge confidence","","...Is that a chandelier?|awe","","No.|small","No, no, no...|rising","NOOOOOO!|dramatic movie scream","...Can I sleep here?|tiny","","Why not?|hurt",""]
A2F={1:"That's a guy's house.|flat",3:"Is he getting it back?|already knows",9:"It's called bullying.|flat correction",11:"Oh, that's you? Thought you were a zombie.|not sorry at all",13:"They do.|dead certain",16:"It's on backwards.|as if normal",19:"Upside down.|as if normal",21:"Want a ride?|casual",24:"He does that.|calm",26:"You'll figure it out.|leaving",27:"There you go.|calm, after a crash",30:"That one holds up the roof.|mild warning",33:"Alone?|one dry word",36:"I can still see you.|from far away",40:"You lost?|dry",42:"Is that the whole thing?|honest question",49:"Nice. I'm on pillars.|casual",52:"Table. <short pause> Table. <short pause> Table.|placing them one by one",54:"All of them.|flat",56:"Where's the rest?|honest question",59:"...Basically.|dry doubt",62:"This is the bathroom.|modest",64:"Growth.|one dry word",66:"That's how that works?|dry",69:"I liked it.|kind for once",77:"Restaurant.|one modest word",80:"Nobody yet.|calm",88:"I got a couch.|content",90:"Where are you going?|suspicious",92:"Is that the same village?|suspicious",96:"You're eating on the floor.|observation",100:"You done?|patient",102:"That's just the living room.|modest",107:"No.|instant",109:"Taken.|one dry word"}
OPF={17:"Spoilers.|dry, one word",19:"Nothing to spoil.|dry"}
NA={81:"Night falls. The caveman must hunt.",82:"He is not very good at it.",85:"Nature is beautiful."}
NAR=('Charon','Hushed, warm, elderly British narrator of a nature documentary, full of wonder.')
OP=["Where would you build your base?|curious, straight to the viewer","A cave?|an idea","No rent.|salesman","No windows.|salesman, cheerful","The jungle?|an idea","Great view.|salesman","...Shouldn't that fall?|slow suspicion","Or... a free house!|discovering a bargain","...Hi.|tiny, to someone very big","...Not free.|flat on the floor, groaning","So, today... caves.|host of a show","Best caveman wins.|challenge","Loser sleeps outside.|threat with a grin","Honestly? He's got no chance.|cocky","Bro! What the <short pause> are you doing?!|hit from behind, outraged","...I stand by that.|dazed, stubborn","Oh, COME ON!!|screaming","","...Why isn't mine blurry?|offended",""]
def more():
    J=[]
    for name,L in(('act2',A2),('open',OP)):
        for k,x in enumerate(L):
            if x:t,h=x.split('|');J.append(dict(id=f'{name}_{k:03d}_me',n=name,k=k,who='me',en=t,text=t,voice=WHO['me'][0],style=WHO['me'][1]+' This line: '+h+'.'+QUICK))
    for name,L in(('act2',A2F),('open',OPF)):
        for k,x in L.items():t,h=x.split('|');J.append(dict(id=f'{name}_{k:03d}_fr',n=name,k=k,who='fr',en=t,text=t,voice=WHO['fr'][0],style=WHO['fr'][1]+' This line: '+h+'.'+QUICK))
    for k,t in NA.items():J.append(dict(id=f'act2_{k:03d}_na',n='act2',k=k,who='me',en=t,text=t,voice=NAR[0],style=NAR[1]))
    return J
def jobs():
    import unicodedata
    J=[]
    for p in read():
        R=[r for r in p['rows'] if r[0]];H=D[p['n']];assert len(H)==len(R),(p['n'],len(H),len(R))
        for k,((w,en,_,_),h) in enumerate(zip(R,H)):
            if w not in WHO or en.strip('. ')=='':continue
            t=re.sub(r'\(.*?\)\s*','',en)
            if h.startswith('='):t,h=h[1:].split('|')
            t=t.replace('—','...').replace('“','"').replace('”','"');J.append(dict(id=f"{p['n']:02d}_{k:02d}_{w}",n=p['n'],k=k,who=w,en=en,text=t,voice=WHO[w][0],style=WHO[w][1]+(' This line: '+h+'.' if h else '')))
    return J+more()
def curl(*a):return subprocess.run(['curl','-sS','-m','90',*a],capture_output=True).stdout
def make(j):
    inp=dict(text=j['text'],style=j['style'],voice=j['voice'],output_format='wav');e=''
    for k in range(5):
        d=json.loads(curl('-X','POST',f'https://api.replicate.com/v1/models/{MODEL}/predictions','-H','Content-Type: application/json','-H','Prefer: wait=50','--data',json.dumps({'input':inp})) or '{}')
        if d.get('status')==402 or 'Insufficient credit' in str(d):raise SystemExit('the account is empty: '+str(d)[:200])
        if 'id' not in d:e=str(d)[:160];time.sleep(11);continue
        t=time.time()
        while d['status'] in('starting','processing') and time.time()-t<150:time.sleep(2);d=json.loads(curl(d['urls']['get']))
        if d['status']=='succeeded':
            o=d['output'];b=curl(o if isinstance(o,str) else o[0])
            if b[:4]==b'RIFF':open(OUT+j['id']+'.wav','wb').write(b);return 'ok'
            e='no sound came back'
        else:e=str(d.get('error'))[:160]
        time.sleep(11)
    return 'FAILED '+e
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);who=[a for a in sys.argv[1:] if a in WHO] or list(WHO);N=[int(x) if x.isdigit() else x for a in sys.argv[1:] if a not in WHO for x in a.split(',')];M=OUT+'made.json';made=json.load(open(M)) if os.path.exists(M) else {}
    J=[j for j in jobs() if j['who'] in who and (not N or j['n'] in N)];J.sort(key=lambda j:({'open':-2,'act2':-1}.get(j['n'],j['n']),j['k']));T=[j for j in J if made.get(j['id'])!=hashlib.md5((j['text']+j['style']+j['voice']).encode()).hexdigest() or not os.path.exists(OUT+j['id']+'.wav')]
    print(len(J),'lines,',len(T),'to make',flush=True)
    for i,j in enumerate(T):
        t=time.time();r=make(j);print(f'{i+1}/{len(T)}',j['id'],r,j['text'][:50],flush=True)
        if r=='ok':
            import fcntl                                                                    # two queues may run side by side, each with parts of its own
            with open(M+'.lock','w') as L:
                fcntl.flock(L,fcntl.LOCK_EX);made=json.load(open(M)) if os.path.exists(M) else {};made[j['id']]=hashlib.md5((j['text']+j['style']+j['voice']).encode()).hexdigest();json.dump(made,open(M,'w'))
        time.sleep(max(0,10.1-(time.time()-t)))
