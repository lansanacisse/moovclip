"""Compose programme.json : 1000 reels (139 fiches exercice + 861 séances)."""
import json,os,random,re,unicodedata
ICI=os.path.dirname(os.path.abspath(__file__)); TOTAL=1000
R=random.Random(2026)
EX=json.load(open(os.path.join(ICI,'exercices.json'),encoding='utf8')); BY={e['id']:e for e in EX}
MUS=dict(quads='quadriceps',glutes='fessiers',hamstrings='ischio-jambiers',calves='mollets',adductors='adducteurs',lats='dorsaux',traps='trapèzes',chest='pectoraux',frontdelt='épaules',sidedelt='épaules',reardelt='épaules',triceps='triceps',biceps='biceps',brachioradialis='avant-bras',forearm='avant-bras',abs='abdominaux',obliques='obliques',lowerback='bas du dos',hipflexors='fléchisseurs de hanche')
TEMPS={'plank':'30 s','side-plank':'20 s/côté','mountain-climber':'30 s'}
COTE={'one-arm-dumbbell-row','dumbbell-bulgarian-split-squat','smith-machine-bulgarian-split-squat','single-leg-dumbbell-deadlift','glute-kickback','single-leg-glute-bridge','concentration-curl','cable-lateral-raise','pallof-press','standing-cable-wood-chop','one-arm-kettlebell-swing','dumbbell-step-up','dumbbell-forward-lunge','dumbbell-reverse-lunge','dead-bug'}
P=lambda *m:(lambda e:e['principal'][0] in m)
G=lambda *m:(lambda e:bool(set(m)&set(e['principal'])))
F=lambda *f:(lambda e:e['famille'] in f)
pousse_h=F('couche','pompe','pompe-inclinee'); tire=lambda e:P('lats')(e) and e['type']=='c'
genou=lambda e:P('quads')(e) and e['type']=='c' and e['famille']!='climber'
hanche=lambda e:e['famille'] in('hinge','pont','swing','hinge1','pont1'); tronc=P('abs','obliques')
epaule=F('militaire','arnold')
# thème : (nom dans le titre, exercices admis, groupes obligatoires, poids)
TH={
 'jambes':('les jambes',lambda e:P('quads','glutes','hamstrings','calves','adductors')(e) and e['famille'] not in('climber',),[genou,hanche],10),
 'fessiers':('les fessiers',G('glutes'),[hanche],10),
 'pectoraux':('les pectoraux',P('chest'),[],8),
 'dos':('le dos',lambda e:P('lats','lowerback')(e),[tire],10),
 'épaules':('les épaules',lambda e:P('frontdelt','sidedelt','reardelt')(e),[epaule],8),
 'biceps':('les biceps',lambda e:P('biceps','brachioradialis')(e),[],4),
 'triceps':('les triceps',P('triceps'),[],4),
 'bras':('les bras',P('biceps','triceps','brachioradialis'),[P('biceps'),P('triceps')],8),
 'abdos':('les abdos',tronc,[],9),
 'haut du corps':('le haut du corps',P('chest','lats','frontdelt','sidedelt','reardelt','biceps','triceps'),[pousse_h,tire,epaule],10),
 'corps entier':('tout le corps',lambda e:e['type']=='c' or tronc(e),[genou,hanche,lambda e:P('chest')(e) and e['type']=='c',tire],10),
 'pecs triceps':('pecs et triceps',P('chest','triceps'),[pousse_h,P('triceps')],5),
 'dos biceps':('dos et biceps',P('lats','biceps'),[tire,P('biceps')],5),
 'jambes abdos':('jambes et abdos',lambda e:P('quads','glutes','hamstrings','abs','obliques')(e),[genou,hanche,tronc],5),
}
LIEU={ # matériel : (sous-titre, codes admis, poids)
 'salle':('En salle','BHPCMKSTR',6),'haltères':('Avec des haltères','HP',4),'maison':('Au poids du corps','P',2),
 'machines':('Avec machines et poulies','MC',3),'barre':('Barre et haltères','BH',3)}
BUT={'muscle':('prise de muscle',{'c':('4 x 10','2 min'),'i':('3 x 12','60 s')}),
 'force':('force',{'c':('5 x 5','3 min'),'i':('3 x 10','90 s')}),
 'endurance':('endurance',{'c':('3 x 15','60 s'),'i':('3 x 20','45 s')}),
 'débutant':('débutant',{'c':('3 x 10','2 min'),'i':('2 x 12','60 s')})}
DUR={'pull-up','chin-up','triceps-dip','chest-dip','zercher-squat','good-morning','ab-wheel-rollout','split-squat-jump','barbell-front-squat','hanging-leg-raise','barbell-deadlift','sumo-deadlift','barbell-walking-lunge','single-leg-dumbbell-deadlift'}
TITRES=['{n} exercices pour {z}','{n} mouvements pour {z}','Ta séance pour {z}','{n} exos pour {z}','Programme pour {z}']
FIN=['Garde une ou deux répétitions en réserve à chaque série.','Commence par une ou deux séries légères pour t\'échauffer.','Augmente la charge quand toutes les séries passent proprement.','Contrôle la descente, ne laisse pas tomber la charge.','Si un mouvement fait mal, arrête et remplace-le.']
def slug(t): return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().lower()).strip('-')
def dose(e,but):
    if but=='force' and e['materiel'] in 'P': but='muscle'
    d,rep=BUT[but][1][e['type']]; s,n=d.split(' x ')
    if e['id'] in TEMPS: return f"{s} x {TEMPS[e['id']]}",'45 s'
    if tronc(e) and int(n)<12: n='12'
    return f"{s} x {n}"+('/côté' if e['id'] in COTE else ''),rep
def exo(e,but): d,r=dose(e,but); return dict(id=e['id'],nom=e['nom'],dose=d,repos=r)
def tags(*t): return ' '.join('#'+re.sub('[^a-z0-9]','',slug(x)) for x in t)
def legende(titre,sous,exos,fin,cat): 
    return titre+'\n'+sous+'\n\n'+'\n'.join(f"{i}. {e['nom']}, {e['dose']}, repos {e['repos']}" for i,e in enumerate(exos,1))+'\n\n'+fin+'\nEnregistre ce reel pour ta prochaine séance.\n\n'+tags(cat,'musculation','fitness','entrainement')+'\n'
def seance(vus):
    for _ in range(4000):
        t=R.choices(list(TH),[v[3] for v in TH.values()])[0]; l=R.choices(list(LIEU),[v[2] for v in LIEU.values()])[0]
        b=R.choices(list(BUT),[5,2,2,3])[0]; n=R.choices([3,4,5],[2,4,5])[0]
        if b=='force' and (l=='maison' or t in('abdos','biceps','triceps','bras')): continue
        nom,ok,groupes,_=TH[t]
        pool=[e for e in EX if ok(e) and e['materiel'] in LIEU[l][1] and not(b=='débutant' and e['id'] in DUR)]
        if l=='haltères': 
            if sum(e['materiel']=='H' for e in pool)<n: continue
        pris=[]
        def ajoute(c):
            c=[e for e in c if e['famille'] not in{x['famille'] for x in pris}]
            if c: pris.append(R.choice(c)); return True
        n=max(n,len(groupes))
        if not all(ajoute([e for e in pool if g(e)]) for g in groupes): continue
        while len(pris)<n and ajoute(pool): pass
        if len(pris)<n: continue
        if l=='haltères' and sum(e['materiel']=='H' for e in pris)*2<n: continue
        s=frozenset(e['id'] for e in pris)
        if any(len(s&v)>=min(len(s),len(v)) - (0 if len(s)<4 else 1) for v in vus): continue
        vus.append(s)
        pris.sort(key=lambda e:(tronc(e),e['type']!='c'))
        return t,l,b,pris
    raise SystemExit('Plus assez de combinaisons différentes')
def main():
    reels=[];vus=[];recents=[]
    for e in EX:
        x=exo(e,'muscle');m=list(dict.fromkeys(MUS[k] for k in e['principal']))
        a=list(dict.fromkeys(MUS[k] for k in e['secondaire'] if MUS[k] not in m))
        fin='Travaille aussi : '+', '.join(a)+'.' if a else R.choice(FIN)
        reels.append(dict(titre=e['nom'],sous_titre='Muscles : '+', '.join(m) if len(m)<3 else 'Muscles : '+', '.join(m[:2]),fin=fin,categorie=m[0],exos=[x]))
    while len(reels)<TOTAL:
        t,l,b,pris=seance(vus)
        titre=R.choice(TITRES).format(n=len(pris),z=TH[t][0]);fin=R.choice([f for f in FIN if l!='maison' or 'charge' not in f])
        reels.append(dict(titre=titre,sous_titre=f"{LIEU[l][0]}, {BUT[b][0]}",fin=fin,categorie=t,exos=[exo(e,b) for e in pris],vedette=0))
    # mélange, sans deux reels de suite sur la même zone
    R.shuffle(reels);ordre=[]
    while reels:
        i=next((i for i,r in enumerate(reels) if not ordre or r['categorie']!=ordre[-1]['categorie']),0);ordre.append(reels.pop(i))
    for i,r in enumerate(ordre,1):
        r['numero']=i;r['fichier']=f"{i:04d}-{slug(r['titre'])}.mp4";r['legende']=legende(r['titre'],r['sous_titre'],r['exos'],r['fin'],r['categorie'])
    json.dump(ordre,open(os.path.join(ICI,'programme.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
    return ordre
if __name__=='__main__': print(len(main()),'reels')
