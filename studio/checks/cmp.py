"""python3 cmp.py heard.txt : heard.txt is what hear.py printed. Shows the paragraphs where neither model heard the script word for word; numbers are compared as numbers."""
import re
num={'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'eleven':11,'twelve':12,'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,'seventeen':17,'eighteen':18,'nineteen':19,'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}
def norm(s):
    s=s.lower().replace('’',"'").replace('per cent','percent').replace('programme','program').replace('traveling','travelling').replace('it has','its').replace("it's",'its')
    s=re.sub(r'\$([\d,.]*\d)\s*(billion|million)?',lambda m:m[1]+(' '+m[2] if m[2] else '')+' dollars',s); s=s.replace('%',' percent').replace(',','')
    s=re.sub(r'(\d+)\.(\d+)',r'\1 point \2',s); w=re.sub(r"[^a-z0-9' ]",' ',s.replace('-',' ')).split(); out=[]; i=0
    while i<len(w):
        if w[i] in num or w[i].isdigit():
            cur=0; tot=0; prev=None; got=False
            while i<len(w) and (w[i] in num or w[i].isdigit() or w[i] in('hundred','thousand') or (w[i]=='a' and i+1<len(w) and w[i+1]=='hundred') or (w[i]=='and' and got and i+1<len(w) and w[i+1] in num and prev in('hundred',))):
                x=w[i]
                if x=='and' or x=='a': i+=1; continue
                if x=='hundred': cur=(cur or 1)*100
                elif x=='thousand': tot+=(cur or 1)*1000; cur=0
                else:
                    v=num.get(x,int(x) if x.isdigit() else 0)
                    if got and prev not in('hundred','thousand') and v>=10 and cur>=10: cur=cur*100+v   # twenty twenty-five
                    elif got and prev in num and num.get(prev,0)<10 and v<10: break
                    else: cur+=v
                prev=x; got=True; i+=1
            out.append(str(tot+cur)); continue
        out.append(w[i]); i+=1
    return ' '.join(out).replace('a hundred','100').replace('a 100','100')
import sys
L=open(sys.argv[1]).read().split('\n'); bad=0
for i in range(0,len(L)-2,3):
    say,wh,pa=L[i][7:],L[i+1][7:],L[i+2][7:]; a,b,c=map(norm,(say,wh,pa))
    if a==b or a==c: continue
    bad+=1; print(L[i][:2],'\n  script ',a,'\n  whisper',b,'\n  parakeet',c)
print('paragraphs where neither model matches the script word for word:',bad)
