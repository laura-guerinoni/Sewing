"""The Colette dress study on the homepage: its card and its page titles for the shortcuts."""
import os,sys,subprocess,json
H=os.path.dirname(os.path.abspath(__file__))
T={'en':dict(t='Colette dress: a study',by='Photo: Dressmaking Amóre',k='Pattern study · {n} pages · reads aloud',p='Every pattern piece with its size, every sewing step in a picture, and a tag that says how sure each fact is. An unofficial study of a dress by Dressmaking Amóre.',go='Open the study',pc='The pieces',pdf='Print (PDF)'),
 'it':dict(t='Vestito Colette: uno studio',by='Foto: Dressmaking Amóre',k='Studio di cartamodello · {n} pagine · si legge ad alta voce',p='Ogni pezzo con le sue misure, ogni passo in un’immagine e un’etichetta che dice quanto è sicuro ogni dato. Uno studio non ufficiale di un vestito di Dressmaking Amóre.',go='Apri lo studio',pc='I pezzi',pdf='Stampa (PDF)'),
 'de':dict(t='Kleid Colette: eine Studie',by='Foto: Dressmaking Amóre',k='Schnittstudie · {n} Seiten · liest sich vor',p='Jedes Schnittteil mit Maßen, jeder Nähschritt als Bild und ein Etikett, das sagt, wie sicher jede Angabe ist. Eine inoffizielle Studie eines Kleids von Dressmaking Amóre.',go='Studie öffnen',pc='Die Teile',pdf='Drucken (PDF)')}
def _run(L,code): return subprocess.run([sys.executable,'-c',code],cwd=H+'/dress',env=dict(os.environ,GUIDE='dress',GUIDE_LANG=L,PYTHONPATH=H),capture_output=True,text=True,check=True).stdout
def info(L):
    "page titles, page count and PDF name of the study in one language"
    return json.loads(_run(L,"import json,dress_text as C;L=__import__('os').environ['GUIDE_LANG'];print(json.dumps(dict(n=len(C.S),pdf=C.PDF[L],t={s['id']:(s['title'] if L=='en' else C.X[L][s['id']][0]) for s in C.S})))"))
def card(L,up,P):
    t=T[L]; i=info(L); u=f'{up}dress/{P[L]}'
    svg=_run(L,"import dress_pics as d;print(d.card_svg(True))").strip()
    # the maker's own photo: the thumbnail of her video, loaded from YouTube, never copied here
    real=f'<img class="real" src="https://i.ytimg.com/vi/Y-NrHB1gTYY/oardefault.jpg" alt="" loading="lazy" referrerpolicy="no-referrer" style="object-position:50% 100%"><span class="by">{t["by"]}</span>'
    return f'<li class="card"><a class="pic duo dress" href="{u}" tabindex="-1" aria-hidden="true">{real}{svg}</a><div><p class="kind">{t["k"].format(n=i["n"])}</p><h3><a href="{u}">{t["t"]}</a></h3><p>{t["p"]}</p><p class="go"><a class="btn" href="{u}">{t["go"]}</a><a href="{u}#pcup">{t["pc"]}</a><a href="{up}dress/{i["pdf"]}">{t["pdf"]}</a></p></div></li>'
