"""The dress on the homepage."""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__))
T={'en':('Summer dress pattern','A short dress with thin straps and a swinging skirt, in EU sizes 34 to 46. Print the pattern on A4 paper, then follow a numbered picture for each step. Nobody has sewn it yet, so make a test dress first.','Open the slides','Print the steps (PDF)','Paper pattern'),
 'it':('Cartamodello vestito estivo','Un vestito corto con spalline sottili e gonna svasata, taglie EU 34–46. Stampa il cartamodello su fogli A4 e segui un’immagine numerata per ogni passo. Nessuno l’ha ancora cucito: fai prima una prova.','Apri le pagine','Stampa i passi (PDF)','Cartamodello'),
 'de':('Schnittmuster Sommerkleid','Ein kurzes Kleid mit dünnen Trägern und schwingendem Rock, EU-Größen 34 bis 46. Druck den Schnitt auf A4-Papier und folge einem nummerierten Bild für jeden Schritt. Noch niemand hat es genäht: Mach zuerst ein Probekleid.','Seiten öffnen','Schritte drucken (PDF)','Papierschnitt')}
PDF={'en':'summer-dress-steps-en.pdf','it':'vestito-estivo-passi-it.pdf','de':'sommerkleid-schritte-de.pdf'}
def card(L,up,P):
    t=T[L]; u=f'{up}dress/{P[L]}'; e=dict(os.environ,GUIDE='dress',GUIDE_LANG=L,PYTHONPATH=H)
    svg=subprocess.run([sys.executable,'-c',"import dress_pics as d;p=d.PN_(-57,50,114,'');p(d.DOTS);d.pretty(p);p.h=1000;print(p.out().replace('var(--pic)','none',1))"],cwd=H+'/dress',env=e,capture_output=True,text=True,check=True).stdout.strip()
    return f'<li class="dress"><a class="pic" href="{u}" tabindex="-1" aria-hidden="true">{svg}</a><div><h2><a href="{u}">{t[0]}</a></h2><p>{t[1]}</p><p class="go"><a class="btn" href="{u}">{t[2]}</a><a href="{u}#sizes">{t[4]}</a><a href="{up}dress/{PDF[L]}">{t[3]}</a></p></div></li>'
