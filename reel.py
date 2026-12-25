import argparse,cv2,json,os,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ICI=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(ICI,'clips','')
CAT={e['id']:e for e in json.load(open(os.path.join(ICI,'exercices.json'),encoding='utf8'))}
W,H,FPS=1080,1920,30
B=S=os.path.join(ICI,'polices','Poppins-Bold.ttf')
# Couleurs et nom de compte, à changer ici
COMPTE=''  # par exemple '@moovclip', vide = rien à l'écran
INK=(24,26,30);RED=(222,44,40);GREY=(98,102,108)
MUS=dict(quads='quadriceps',glutes='fessiers',hamstrings='ischio-jambiers',calves='mollets',adductors='adducteurs',lats='dorsaux',traps='trapèzes',chest='pectoraux',frontdelt='épaules avant',sidedelt='épaules latérales',reardelt='épaules arrière',triceps='triceps',biceps='biceps',brachioradialis='avant-bras',forearm='avant-bras',abs='abdominaux',obliques='obliques',lowerback='bas du dos',hipflexors='fléchisseurs de hanche')
M=80; CY=560  # marge, haut du clip
def wrap(d,t,f,w):
    L=[''];
    for x in t.split():
        n=(L[-1]+' '+x).strip()
        if d.textlength(n,font=f)<=w: L[-1]=n
        else: L.append(x)
    return L
def ligne(d,t,x,y,size,col):
    while d.textlength(t,font=ImageFont.truetype(S,size))>W-M-x: size-=2
    d.text((x,y),t,font=ImageFont.truetype(S,size),fill=col)
def block(d,t,y,size,maxl,col=INK):
    while True:
        f=ImageFont.truetype(B,size);L=wrap(d,t,f,W-2*M)
        if len(L)<=maxl and all(d.textlength(l,font=f)<=W-2*M for l in L): break
        size-=4
    for l in L: d.text((M,y),l,font=f,fill=col);y+=int(size*1.04)
    return y+int(size*.2)
def frames(id):
    c=cv2.VideoCapture(SRC+id+'.mp4');o=[]
    while True:
        k,f=c.read()
        if not k:return o
        o.append(cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
def bars(img,n,cur,p):
    g=12;w=(W-2*M-g*(n-1))/n
    for i in range(n):
        x=int(M+i*(w+g));cv2.rectangle(img,(x,236),(int(x+w),243),(205,206,204),-1)
        q=1 if i<cur else p if i==cur else 0
        if q>0: cv2.rectangle(img,(x,236),(int(x+w*q),243),RED,-1)
def scenes(r):
    n=len(r['exos']); out=[]
    out.append(('hook',r['exos'][r.get('vedette',0)]['id'],2.6))
    for i,e in enumerate(r['exos']): out.append((i,e['id'],CAT[e['id']]['duree']*(3 if n==1 else 1) if n==1 or CAT[e['id']]['duree']>=3.5 else CAT[e['id']]['duree']*2))
    out.append(('fin',r['exos'][-1]['id'],3)); return out
def base(r,k,bg):
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    if k=='hook':
        y=block(d,r['titre'],236,140,2); ligne(d,r['sous_titre'],M,y+16,52,RED)
    elif k=='fin':
        y=block(d,'Enregistre la séance' if len(r['exos'])>1 else 'Enregistre ce reel',250,120,1)
        for e in r['exos']:
            f=ImageFont.truetype(S,54);y+=34
            t=e['dose'];z=54
            while d.textlength(e['nom'],font=f)+d.textlength(t,font=f)>W-2*M-30: z-=2;f=ImageFont.truetype(S,z)
            d.text((M,y),e['nom'],font=f,fill=INK);d.text((W-M-d.textlength(t,font=f),y),t,font=f,fill=RED)
            y+=84;d.line((M,y,W-M,y),fill=(205,206,204),width=2)
        f=ImageFont.truetype(S,48)
        for l in wrap(d,r['fin'],f,W-2*M): d.text((M,y+44),l,font=f,fill=GREY);y+=58
    else:
        e=r['exos'][k];y=block(d,e['nom'],268,112,2)
        m=[]
        for x in CAT[e['id']]['principal']:
            if MUS[x] not in m:m.append(MUS[x])
        ligne(d,', '.join(m).capitalize(),M,y+8,50,RED)
    if COMPTE: d.text((M,170),COMPTE,font=ImageFont.truetype(S,38),fill=GREY)
    return np.array(im)
def dose(img,r,k,bg):
    e=r['exos'][k];im=Image.fromarray(img);d=ImageDraw.Draw(im)
    f=ImageFont.truetype(B,92)
    d.text((M,1500),e['dose'],font=f,fill=INK)
    x=M+d.textlength(e['dose'],font=f)+30
    d.text((x,1536),'repos '+e['repos'],font=ImageFont.truetype(S,50),fill=GREY)
    return np.array(im)
def gen(r,only=None):
    n=len(r['exos']);idx=0
    for k,id,dur in scenes(r):
        N=round(dur*FPS)
        want=[j for j in range(N) if only is None or idx+j in only]
        if want:
            fr=frames(id);bg=tuple(int(v) for v in fr[0][8,8]);b=base(r,k,bg)
            # l'arrière-plan du clip prolonge celui de la page
            oy=CY-60
            for j in want:
                img=b.copy()
                if k!='fin':
                    c=fr[j%len(fr)];zone=img[oy:oy+1080];np.minimum(zone,c,out=zone)
                if isinstance(k,int): img=np.minimum(img,D(r,k,bg)); bars(img,n,k,(j+1)/N)
                yield img
        idx+=N
_c={}
def D(r,k,bg):
    q=(r['fichier'],k)
    if q not in _c:_c.clear();_c[q]=dose(np.full((H,W,3),255,np.uint8),r,k,bg)
    return _c[q]
def render(r,out):
    t=out+'.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',t],stdin=subprocess.PIPE)
    for f in gen(r): p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait()==0: os.rename(t,out)
def plage(t):
    a,_,b=t.partition('-');return range(int(a),int(b or a)+1)
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Fabrique les reels du programme')
    p.add_argument('numeros',help='par exemple 1-50 ou 12')
    p.add_argument('--programme',default=os.path.join(ICI,'programme.json'))
    p.add_argument('--sortie',default=os.path.join(ICI,'sortie'))
    p.add_argument('--apercu',action='store_true',help='une image par reel au lieu de la vidéo')
    a=p.parse_args();os.makedirs(a.sortie,exist_ok=True)
    prog={r['numero']:r for r in json.load(open(a.programme,encoding='utf8'))}
    for i in plage(a.numeros):
        if i not in prog: continue
        r=prog[i];out=os.path.join(a.sortie,r['fichier'])
        if a.apercu:
            t=set();s=0
            for k,_,d in scenes(r): t.add(s+round(d*FPS)//2);s+=round(d*FPS)
            Image.fromarray(np.hstack([cv2.resize(f,(400,711),interpolation=cv2.INTER_AREA) for f in gen(r,t)])).save(out[:-4]+'.png')
        elif not os.path.exists(out): render(r,out)
        print(r['fichier'],flush=True)
        open(os.path.join(a.sortie,r['fichier'][:-4]+'.txt'),'w',encoding='utf8').write(r['legende'])
