"""Build the source-backed, bilingual deck diary. Only dist is public."""
from pathlib import Path
from collections import Counter
import json,html,hashlib,shutil
from decimal import Decimal
from card_views import card_browser, COPY as CARD_COPY
from build_collection import attach_decks
P=Path(__file__).resolve().parent;DIST=P/'dist';DIST.mkdir(exist_ok=True)
H=json.loads((P/'data/hub.json').read_text());VERS={f.stem:json.loads(f.read_text()) for f in sorted((P/'data/versions').glob('*.json'))};DECKS={d['id']:d for d in H['decks']}
G={l:json.loads((P/('guide.json' if l=='it' else 'guide.en.json')).read_text()) for l in ['it','en']}
STATE=json.loads((P/'translation-state.json').read_text())
CC=json.loads((P/'collection-copy.json').read_text());assert hashlib.sha256((P/'collection-copy.json').read_bytes()).hexdigest()==STATE['collection'],'Collection copy changed: review IT + EN and update translation-state.json'
PLAN=json.loads((P/'data/broodscale-plan.json').read_text())
PROGRESS=json.loads((P/'data/broodscale-progress.json').read_text())
PC=json.loads((P/'broodscale-copy.json').read_text());assert hashlib.sha256((P/'broodscale-copy.json').read_bytes()).hexdigest()==STATE['broodscale'],'Plan copy changed: review IT + EN and update translation-state.json'
EPLAN=json.loads((P/'data/eldrazi-tron-plan.json').read_text())
EPROGRESS=json.loads((P/'data/eldrazi-tron-progress.json').read_text())
EC=json.loads((P/'eldrazi-tron-copy.json').read_text());assert hashlib.sha256((P/'eldrazi-tron-copy.json').read_bytes()).hexdigest()==STATE['eldrazi-tron'],'Eldrazi plan copy changed: review IT + EN and update translation-state.json'
def _shape(a,b,where):
 assert type(a) is type(b),where
 if isinstance(a,dict):
  assert set(a)==set(b),where
  for k in a:_shape(a[k],b[k],where+'.'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),where
  for i,(x,y) in enumerate(zip(a,b)):_shape(x,y,f'{where}[{i}]')
_shape(EC['it'],EC['en'],'eldrazi copy')
def _eur(x):return Decimal(str(x))
_boards=[x for board in EPLAN['boards'].values() for x in board]
assert sum(x['qty'] for x in EPLAN['boards']['mainboard'])==60 and sum(x['qty'] for x in EPLAN['boards']['sideboard'])==15
assert sum((_eur(x['estimateEur']) for x in _boards),_eur(0))==_eur(EPLAN['missingEstimateEur'])
_banned={'Basking Broodscale','Malevolent Rumble','Blade of the Bloodchief'}
assert not ({x['card'] for x in _boards}|{x['card'] for s in EPLAN['stages'] for x in s['purchases']})&_banned
assert EPROGRESS=={'startMonth':'2026-12','currentMonth':1,'completedMonths':0,'actualSpendEur':0,'purchasedCards':0}
_spend=_eur(0)
for _stage in EPLAN['stages']:
 _stage_spend=sum((_eur(x['subtotalEur']) for x in _stage['purchases']),_eur(0));assert _stage_spend==_eur(_stage['spendEur']);_spend+=_stage_spend
assert _spend==_eur(EPLAN['missingEstimateEur'])
_m1=EPLAN['stages'][0]
assert _eur(_m1['budgetEur'])+_eur(_m1['carryoverInEur'])-_eur(_m1['spendEur'])==_eur(_m1['carryoverOutEur'])
ASSETS=json.loads((P/'card-images.json').read_text())
COLL=json.loads((P/'data/collection.json').read_text());attach_decks(COLL['cards'])
for l in G:assert hashlib.sha256((P/('guide.json' if l=='it' else 'guide.en.json')).read_bytes()).hexdigest()==STATE[l],'Translation changed: review and update translation-state.json'
assert G['it']['deck']==G['en']['deck'] and G['it']['plans']==G['en']['plans']
for board_name in ['mainboard','sideboard']:
 assert {n:x['quantity'] for n,x in G['it']['deck'][board_name].items()}==VERS['mono-green-2026-09-10-warg'][board_name], 'Guide no longer matches its dated version'
PDF={'it':'mono-green-landfall-galactus-11-settembre-2026.pdf','en':'mono-green-landfall-galactus-11-september-2026-en.pdf'}
for f in PDF.values():shutil.copy2(P/'pdf'/f,DIST/f)
esc=html.escape
WORDS={
 'decks':('Mazzi','Decks'),'modern':('Modern','Modern'),'collection':('Collezione','Collection'),'journal':('Diario','Journal'),'guides':('Guide','Guides'),'skip':('Vai al contenuto','Skip to content'),'index':('Indice','Contents'),'menu':('Menu','Menu'),'top':('Torna all’inizio','Back to top'),
 'home_title':('I mazzi, e quello<br/><i>che mi insegnano.</i>','Decks, and what<br/><i>they teach me.</i>'),'home_intro':('Liste, cambi di idea e serate al tavolo. La storia dei miei mazzi di Magic, una versione alla volta.','Lists, changes of mind and nights at the table. The story of my Magic decks, one version at a time.'),
 'active':('Attivo','Active'),'archived':('Archiviato','Archived'),'incomplete':('Incompleto','Incomplete'),'proposal':('Proposta','Proposal'),'current':('Preparato','Prepared'),'planned':('In programma','Planned'),'reported':('Resoconto','Reported'),'preparation':('Preparazione','Preparation'),
 'latest_saved':('Ultima lista conservata','Latest saved list'),'latest':('La lista attuale','Current list'),'history':('Storia del mazzo','Deck history'),'read_guide':('Apri la guida','Read the guide'),'upcoming':('La prossima serata','Next session'),'recent':('Ultime dal diario','Latest journal entries'),'all_decks':('Tutti i mazzi','All decks'),'archive_intro':('Mazzi attivi e liste conservate. Ogni snapshot mantiene la propria data, anche quando il mazzo cambia.','Active decks and preserved lists. Each snapshot keeps its own date, even as the deck changes.'),
 'filter_decks':('Mostra i mazzi','Show decks'),'all':('Tutti','All'),'versions':('Versioni conservate','Preserved versions'),'view_version':('Apri questa versione','Open this version'),'main':('Main deck','Main deck'),'side':('Sideboard','Sideboard'),'download_list':('Scarica la lista','Download the list'),'compare':('Cosa è cambiato','What changed'),'from_previous':('Rispetto alla versione precedente','Compared with the previous version'),'in':('Dentro','In'),'out':('Fuori','Out'),'unchanged':('Nessuna modifica','No changes'),'first_version':('Prima lista conservata per questo mazzo.','First preserved list for this deck.'),
 'recorded_count':('Conteggio delle righe conservate','Count of the preserved rows'),'source_count':('Conteggio dichiarato nel documento','Count stated in the document'),'not_current':('Snapshot storico: non è una raccomandazione di legalità attuale.','Historical snapshot: not a recommendation about current legality.'),
 'sessions':('Serate collegate','Related sessions'),'none_sessions':('Non ci sono ancora resoconti collegati a questo mazzo.','No session reports are linked to this deck yet.'),'journal_intro':('Risultati, preparazione e cose da ricordare. Una serata resta legata alla sua lista quando quella versione è stata conservata.','Results, preparation and lessons worth keeping. A session stays linked to its list when that version has been preserved.'),
 'no_result':('Nessun risultato registrato','No result recorded'),'prepared_list':('Lista preparata per la serata','List prepared for this session'),'played_list':('Lista usata nella serata','List used in this session'),'unknown_list':('La lista esatta della serata non è stata conservata.','The exact list used in this session was not preserved.'),'notes':('Cosa resta della serata','Notes from the session'),'read_entry':('Leggi il resoconto','Read the entry'),
 'guide_intro':('Guide pratiche legate a una versione del mazzo. Da leggere al telefono, oppure da scaricare in PDF.','Practical guides tied to a deck version. Read on your phone or download as a PDF.'),'guide_title':('Mono Green<br/><i>Landfall.</i>','Mono Green<br/><i>Landfall.</i>'),'guide_sub':('La guida per sederti al tavolo con un piano. Dodici mani iniziali, le interazioni del mazzo e la side, carta per carta.','A guide to sitting down with a plan. Twelve opening hands, the deck’s interactions and its sideboard, card by card.'),'guide_nav':('In questa guida','In this guide'),'pdf':('Scarica PDF italiano','Download English PDF'),'pdf_short':('PDF italiano','English PDF'),'hands_title':('Hai sette carte.<br/>Le tieni?','Seven cards.<br/>Do you keep?'),'hands_intro':('Apri un esempio per vedere le sette carte, la scelta e i primi turni. Tutte le mani usano carte della versione conservata.','Open an example to see all seven cards, the decision and the first turns. Every hand uses cards from the preserved version.'),'hands_count':('12 esempi','12 examples'),'hands_nav':('12 mani iniziali','12 opening hands'),'filter_hands':('Mostra gli esempi','Show examples'),'all_hands':('Tutte le mani','All hands'),'keep':('Da tenere','Keep'),'mulligan':('Da cambiare','Mulligan'),'depends':('Dipende dal matchup','Depends on the matchup'),'examples_visible':('esempi visibili','examples visible'),'why':('Perché','Why'),'line':('Come partire','Opening sequence'),'london':('Dopo un mulligan peschi di nuovo sette. Quando decidi di tenere, ne metti una in fondo per ogni mulligan fatto.','After a mulligan, draw seven again. Once you decide to keep, put one card on the bottom for each mulligan taken.'),
 'snapshot_guide':('Guida della versione del 10 settembre 2026','Guide for the September 10, 2026 version'),'related':('Da dove arriva','Where it came from'),'version_date':('Versione del','Version dated'),'footer':('Moxie raccoglie la storia dei miei mazzi. Le liste storiche e i resoconti incompleti mantengono i loro limiti.','Moxie collects the history of my decks. Historical lists and incomplete reports retain their limitations.'),'disclaimer':('Guida indipendente, non affiliata a Wizards of the Coast. Magic: The Gathering è un marchio di Wizards of the Coast.','Independent guide, not affiliated with Wizards of the Coast. Magic: The Gathering is a trademark of Wizards of the Coast.'),'counts_unit':('carte','cards'),'visit_deck':('Vai al mazzo','View deck'),'no_stats':('I resoconti disponibili non bastano per calcolare statistiche complessive attendibili.','The available reports are not enough to calculate reliable overall statistics.'),'language':('Lingua','Language')}
def t(k,l):return WORDS[k][0 if l=='it' else 1]
def tx(x,l):return x[l] if isinstance(x,dict) else x
CURRENT_PLAN='modern/eldrazi-tron';ARCHIVE_PLAN='modern/broodscale'
SLUGS={'collection':{'it':'collezione','en':'collection'},'modern':{'it':CURRENT_PLAN,'en':CURRENT_PLAN}}
def lpath(k,l):return SLUGS[k][l] if k in SLUGS else k
def route(l,path=''):return '/'+l+'/'+path.strip('/')+('/' if path.strip('/') else '')
def deckpath(d):return 'decks/'+d['id']
def versionpath(v):return 'decks/'+v['deck_id']+'/versions/'+v['id']
def eventpath(e):return 'journal/'+e['id']
def guidepath():return 'guides/mono-green-landfall'
def currentguidepath():return DECKS['mono-green-landfall'].get('guide_path',guidepath())
def a(u,label,cl=''):return f'<a class="{cl}" href="{esc(u,quote=True)}">{label}</a>'
def badge(status,l):return f'<span class="status {status}">{t(status,l)}</span>'
def dates(date,l):
 year,month,day=date.split('-');months={'it':['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'],'en':['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']}
 return (f'{int(day)} {months[l][int(month)-1]} {year}' if l=='it' else f'{months[l][int(month)-1]} {int(day)}, {year}')
ROUTES={}
def theme(d):return 'theme-'+''.join(d['colors']).lower()
def shell(l,path,title,body,nav=None,section='',deck_id=None,paths=None):
 paths=paths or {'it':path,'en':path};path=paths[l]
 page_theme=('deck-theme '+theme(DECKS[deck_id])) if deck_id else ''
 other='en' if l=='it' else 'it';canonical='https://moxie.jaack.me'+route(l,paths[l])
 langs=''.join(f'<a data-language href="{route(ll,paths[ll])}" lang="{ll}" hreflang="{ll}"'+(' aria-current="page"' if ll==l else '')+f'>{ll.upper()}</a>' for ll in ['it','en'])
 globalnav=''.join(a(route(l,lpath(k,l)),t(k,l),'jk-sw keep selected' if section==k else 'jk-sw keep') for k in ['decks','modern','journal','guides','collection'])
 toc=''
 if nav:
  links='<nav aria-label="'+t('index',l)+'">'+''.join(a('#'+key,esc(label)) for key,label in nav)+'</nav>'
  toc=f'<details class="mobile-menu"><summary>{t("index",l)}</summary>{links}</details>'
  left=f'<aside class="sidebar"><p>{t("guide_nav",l)}</p>{links}</aside>'
 else:left=''
 document=f'''<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="color-scheme" content="light dark"><meta name="theme-color" content="#eef1f4"><meta name="description" content="{esc(title,quote=True)} - Moxie"><title>{esc(title)} | Moxie</title><link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="it" href="https://moxie.jaack.me{route('it',paths['it'])}"><link rel="alternate" hreflang="en" href="https://moxie.jaack.me{route('en',paths['en'])}"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><script src="/theme.js" data-light-from="7" data-light-to="19" data-key="jaack.theme"></script><link rel="stylesheet" href="/jaack.css"><link rel="stylesheet" href="/style.css"><script src="/jaack.js" defer></script><script src="/app.js" defer></script><script src="/nav-menu.js" defer></script><script src="/cards.js" defer></script>{'<script src="/moxie-collection.js" defer></script>' if section=='collection' else ''}</head><body id="top" class="{page_theme}" data-lang="{l}" data-page="{esc(path or 'home',quote=True)}"><div class="jk-bg" aria-hidden="true"><i></i><i></i><i></i></div><a class="skip" href="#content">{t('skip',l)}</a><header class="jk-top jk-glass hub-header"><a class="jk-mark brand" href="{route(l)}">moxie<span class="dot" aria-hidden="true">.</span></a><div class="hub-tools" id="hub-menu"><nav class="jk-links global-nav" aria-label="Moxie">{globalnav}</nav><nav class="language" aria-label="{t('language',l)}">{langs}</nav></div><span data-jk-theme-switch></span><button class="nav-menu-toggle" type="button" aria-expanded="false" aria-controls="hub-menu">{t("menu",l)}</button></header>{toc}<div class="layout {'with-toc' if nav else 'hub-layout'}">{left}<main id="content">{body}<footer><p>{'Aggiornato il' if l=='it' else 'Updated'} {dates(H['updated'],l)} · IT | EN</p><p>{t('footer',l)}</p><p>{t('disclaimer',l)}</p></footer></main></div><a class="backtop" href="#top" aria-label="{t('top',l)}">↑</a></body></html>'''
 out=DIST/l/path/'index.html' if path else DIST/l/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(document);ROUTES[route(l,path)]=out
 return document

def deckrow(d,l):
 v=VERS[d['latest_version']];count=f'{v["counts"]["main"]} + {v["counts"]["side"]}'
 return f'<article class="archive-row {theme(d)}" data-status="{d["status"]}"><div class="row-meta">{badge(d["status"],l)}<span>{esc(tx(d["format"],l))}</span><span>{count}</span></div><h2>{a(route(l,deckpath(d)),esc(d["name"]))}</h2><p>{esc(tx(d["summary"],l))}</p><span class="small">{dates(v["date"],l)}</span></article>'
def eventrow(e,l):
 result=tx(e['result'],l) if e['result'] else t('no_result',l)
 deck_theme=theme(DECKS[e['deck_id']]) if e.get('deck_id') else ''
 venue=f'<p>{esc(e["venue"])}</p>' if e.get('venue') else ''
 return f'<article class="journal-row {deck_theme}"><div class="row-meta"><time datetime="{e["date"]}">{dates(e["date"],l)}</time>{badge(e["status"],l)}</div><h3>{a(route(l,eventpath(e)),esc(tx(e["title"],l)))}</h3>{venue}<p>{esc(tx(e["summary"],l))}</p><span class="small">{esc(result)}</span></article>'
def board_html(b,l,label):
 return card_browser(b,l,label)
def sortedversions(did):return sorted([v for v in VERS.values() if v['deck_id']==did],key=lambda v:(v['date'],{'archived':0,'incomplete':0,'proposal':1,'current':2}[v['status']]))
def changes(v,l):
 vs=sortedversions(v['deck_id']);ix=vs.index(v)
 if ix==0:return '<p class="small">'+t('first_version',l)+'</p>'
 old=vs[ix-1];out=f'<p class="small">{t("from_previous",l)}: {a(route(l,versionpath(old)),esc(tx(old["label"],l)))}</p>'
 for board,key in [('mainboard','main'),('sideboard','side')]:
  ins={n:v[board].get(n,0)-old[board].get(n,0) for n in set(v[board])|set(old[board]) if v[board].get(n,0)>old[board].get(n,0)};outs={n:old[board].get(n,0)-v[board].get(n,0) for n in set(v[board])|set(old[board]) if old[board].get(n,0)>v[board].get(n,0)}
  out+='<h3>'+t(key,l)+'</h3>'
  if not ins and not outs:out+='<p>'+t('unchanged',l)+'</p>'
  for label,items,sign in [('in',ins,'+'),('out',outs,'−')]:
   if items:out+='<p><strong>'+t(label,l)+':</strong> '+', '.join(f'{sign}{q} {esc(n)}' for n,q in sorted(items.items()))+'</p>'
 return out

def render_guide(l):
 g=G[l];blocksout=[]
 def prose(x):
  pairs={'it': [('I piani alle pagine 15-17','I piani nelle sezioni della side'),('di pagina 16','nella sezione mazzi blu'),('pagine 18-23','<a href="#hands">esempi di mani iniziali</a>')], 'en':[('pages 15-17','the sideboard sections'),('page 16','the blue-decks section'),('pages 18-23','<a href="#hands">opening-hand examples</a>')]}
  for x1,x2 in pairs[l]:x=x.replace(x1,x2)
  return x
 nav=[('hands',t('hands_nav',l))]
 for pg in g['pages']:
  if pg['key']=='index' or pg['key'].startswith('hands-'):continue
  nav.append((pg['key'],pg['title']));bs=[];rows=[]
  def flush():
   if rows:bs.append('<ul class="deck-list">'+''.join(rows)+'</ul>');rows.clear()
  for kind,x in pg['blocks']:
   if kind=='row':
    q,n,u=x;rows.append(f'<li><span class="quantity">{q}</span><a target="_blank" rel="noopener noreferrer" href="{esc(u,quote=True)}">{esc(n)}</a></li>');continue
   flush()
   if kind=='heading':bs.append('<h3>'+esc(x)+'</h3>')
   elif kind=='box':bs.append('<aside class="note">'+prose(x)+'</aside>')
   elif kind=='ref':bs.append(f'<p class="reference"><a href="{esc(x[1],quote=True)}" target="_blank" rel="noopener noreferrer">{esc(x[0])} ↗</a></p>')
   elif kind in ['body','small','plan']:bs.append(f'<p class="{kind}">'+prose(x)+'</p>')
  flush()
  content=''.join(bs)
  if pg['key'] in ['main','side']:
   board_name='mainboard' if pg['key']=='main' else 'sideboard'
   content=card_browser({n:x['quantity'] for n,x in g['deck'][board_name].items()},l,t(pg['key'],l),content)
  blocksout.append(f'<section class="chapter" id="{pg["key"]}"><h2>{esc(pg["title"])}</h2>'+content+'</section>')
 hands=[]
 for i,h in enumerate(g['hands'],1):
  verdict=h['verdict'];category='depends' if verdict in ['DIPENDE','DEPENDS'] else 'mulligan' if verdict=='MULLIGAN' else 'keep';cards=''.join(f'<li><span>{q}</span> {esc(n.split(" //")[0])}</li>' for n,q in Counter(h['cards']).items())
  hands.append(f'<details class="hand" data-verdict="{category}" id="hand-{h["id"]}"><summary><span class="hand-number">{i:02}</span><span class="hand-title">{esc(h["title"])}</span><span class="verdict {category}">{esc(verdict)}</span></summary><div class="hand-body"><p class="context">{esc(h["context"])}</p><ul class="hand-cards">{cards}</ul><p><strong>{t("why",l)}.</strong> {esc(h["reason"])}</p><p><strong>{t("line",l)}.</strong> {esc(h["line"])}</p><aside class="note">{esc(h["lesson"])}</aside></div></details>')
 handsection=f'<section id="hands" class="chapter"><div class="section-heading"><h2>{t("hands_title",l)}</h2><span class="counter">{t("hands_count",l)}</span></div><p>{t("hands_intro",l)}</p><label class="filter-label" for="hand-filter">{t("filter_hands",l)}</label><select id="hand-filter" data-filter="hands"><option value="all">{t("all_hands",l)}</option><option value="keep">{t("keep",l)}</option><option value="mulligan">{t("mulligan",l)}</option><option value="depends">{t("depends",l)}</option></select><p id="hand-count" class="small" aria-live="polite">12 {t("examples_visible",l)}</p>'+''.join(hands)+f'<p class="small">{t("london",l)}</p></section>'
 v=VERS['mono-green-2026-09-10-warg']
 intro=f'<header class="intro"><p class="breadcrumb">{a(route(l,"guides"),t("guides",l))} / Mono Green Landfall</p><h1>{t("guide_title",l)}</h1><p>{t("guide_sub",l)}</p><p class="small">{a(route(l,versionpath(v)),t("snapshot_guide",l))}</p><div class="actions">{a("#hands",t("hands_nav",l),"button primary")}{a("/"+PDF[l],t("pdf",l)+" · 24", "button")}</div></header>'
 if currentguidepath()!=guidepath():
  current=VERS[DECKS['mono-green-landfall']['latest_version']]
  message={'it':'Questa guida e i PDF descrivono la lista del 10 settembre. Il piano del 1° ottobre, con due Torpor Orb in side, resta conservato. La lista attuale è quella del 10 dicembre 2026 e sostituisce quella del 27 novembre.','en':'This guide and its PDFs describe the September 10 list. The October 1 plan, with two Torpor Orbs in the sideboard, stays preserved. The current list is dated December 10, 2026 and replaces the November 27 list.'}
  intro+='<aside class="note"><p>'+message[l]+'</p>'+a(route(l,currentguidepath()),'Torpor Orb · 1 ottobre 2026' if l=='it' else 'Torpor Orb · October 1, 2026','button')+a(route(l,versionpath(current)),t('latest',l),'button primary')+'</aside>'
 return shell(l,guidepath(),'Mono Green Landfall - '+t('guides',l),intro+handsection+''.join(blocksout),nav,'guides',deck_id='mono-green-landfall')

def render_current_guide(l):
 d=DECKS['mono-green-landfall'];v=VERS['mono-green-2026-10-01-torpor'];current=VERS[d['latest_version']]
 title={'it':'Mono Green Landfall: il piano con Torpor Orb','en':'Mono Green Landfall: the Torpor Orb plan'}
 replaced={'it':'Questa pagina conserva il piano del 1° ottobre 2026. La lista del 10 dicembre 2026 la sostituisce.','en':'This page preserves the October 1, 2026 plan. The December 10, 2026 list replaces it.'}
 intro=f'<header class="intro"><p class="breadcrumb">{a(route(l,"guides"),t("guides",l))} / Mono Green Landfall</p><h1 class="version-title">{title[l]}</h1><p>{dates(v["date"],l)} · 60 + 15</p><aside class="note">{esc(tx(v["note"],l))}</aside><aside class="note"><p>{replaced[l]}</p>{a(route(l,versionpath(current)),t("latest",l),"button primary")}</aside><div class="actions">{a(route(l,versionpath(v)),esc(tx(v["label"],l)),"button")}{a("/versions/"+v["id"]+".txt",t("download_list",l),"button")}</div></header>'
 nav=[];sections=[]
 for section in d['guide_sections']:
  key=section['id'];label=tx(section['title'],l);nav.append((key,label))
  sections.append(f'<section class="chapter" id="{key}"><h2>{esc(label)}</h2>'+''.join('<p>'+esc(tx(p,l))+'</p>' for p in section['paragraphs'])+'</section>')
 for board,key in [('mainboard','main'),('sideboard','side')]:
  label=t(key,l);nav.append((key,label));sections.append(f'<section class="chapter" id="{key}"><h2>{label} · {v["counts"][key]}</h2>{board_html(v[board],l,label)}</section>')
 references={'it':'Carte e regole','en':'Cards and rules'};nav.append(('references',references[l]))
 sources=[('Torpor Orb · Mystery Booster 2 #236','https://scryfall.com/card/mb2/236/torpor-orb'),('Sunderflock','https://scryfall.com/card/ecl/74/sunderflock'),('Leatherhead, Swamp Stalker','https://scryfall.com/card/tmt/117/leatherhead-swamp-stalker'),('Wizards · Torpor Orb','https://magic.wizards.com/en/news/feature/outlaws-of-thunder-junction-release-notes'),('Wizards · Saga chapters','https://magic.wizards.com/en/news/feature/final-fantasy-mechanics')]
 sections.append('<section class="chapter" id="references"><h2>'+references[l]+'</h2>'+''.join('<p>'+a(u,esc(label))+'</p>' for label,u in sources)+'</section>')
 archive={'it':'Mani iniziali e guida del 10 settembre','en':'Opening hands and the September 10 guide'}
 sections.append('<section class="chapter"><h2>'+archive[l]+'</h2><p>'+('Il main è invariato. Gli esempi di mani restano utili; per la side usa il piano aggiornato sopra.' if l=='it' else 'The main is unchanged. The opening-hand examples remain useful; use the updated plan above for the sideboard.')+'</p>'+a(route(l,guidepath())+'#hands',t('hands_nav',l),'button')+'</section>')
 shell(l,currentguidepath(),title[l],intro+''.join(sections),nav,'guides',deck_id=d['id'])

def money(x,l):
 if x is None:return '—'
 s=f'{x:,.2f}'
 return ('€ '+s.replace(',','X').replace('.',',').replace('X','.')) if l=='it' else '€'+s
def render_collection(l):
 c=CC[l];T=COLL['totals'];asof=COLL.get('prices_as_of')
 finish=lambda f:c[f]
 stat=lambda v,label,cl='':f'<div class="stat {cl}"><strong>{v}</strong><span>{label}</span></div>'
 asof_txt=(c['prices_as_of']+' '+dates(asof,l)) if asof else c['price_note']
 totals='<div class="collection-totals" aria-label="'+esc(c['title'],quote=True)+'">'+stat(f"{T['cards']:,}".replace(',','.' if l=='it' else ','),c['cards'])+stat(T['unique'],c['unique'])+stat(T['sets'],c['sets'])+stat(money(T['value_eur'],l),c['total'],'stat-value')+'</div>'
 note=f'<p class="small collection-note">{esc(asof_txt)}. {esc(c["price_note"])}'+(f' {T["unpriced_cards"]} {esc(c["unpriced"])}.' if T['unpriced_cards'] else '')+'</p>'
 deckname={d['id']:d['name'] for d in H['decks']}
 head=''.join(f'<th scope="col"{" class=num" if k in ("qty","price","value") else ""}>{esc(c[k])}</th>' for k in ['name','set','number','finish','language','qty','price','value'])
 rows=[]
 for x in COLL['cards']:
  flag=' <span class="price-flag" title="'+esc(c['snapshot_note'],quote=True)+'">*</span>' if x['price_source']=='snapshot' else ''
  decks=(' <span class="deck-tags">'+' · '.join(esc(deckname[d]) for d in x['decks'])+'</span>') if x['decks'] else ''
  rows.append(f'<tr><th scope="row"><a href="{esc(x["scryfall_uri"],quote=True)}" target="_blank" rel="noopener noreferrer">{esc(x["name"])}</a>{decks}</th><td><abbr title="{esc(COLL["sets"].get(x["set"],x["set"]),quote=True)}">{esc(x["set"].upper())}</abbr></td><td>{esc(x["collector_number"])}</td><td>{esc(finish(x["finish"]))}</td><td>{esc(c["languages"].get(x["language"],x["language"]))}</td><td class="num">{x["count"]}</td><td class="num">{money(x["price_eur"],l)}{flag}</td><td class="num">{money(x["value_eur"],l)}</td></tr>')
 table=f'<div class="collection-table-wrap"><table class="collection-table"><thead><tr>{head}</tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
 copy=json.dumps({k:v for k,v in c.items()},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 decks=json.dumps(deckname,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 body=f'<header class="intro"><h1>{esc(c["title"])}</h1><p>{esc(c["intro"])}</p></header>{totals}{note}<section class="collection" data-collection data-src="/collection.json" id="collection"><script type="application/json" class="collection-copy">{copy}</script><script type="application/json" class="collection-decks">{decks}</script><div class="collection-app" hidden></div><p class="collection-status small" role="status" aria-live="polite"></p><div class="collection-static">{table}</div></section>'
 shell(l,lpath('collection',l),c['nav'],body,section='collection',paths={'it':lpath('collection','it'),'en':lpath('collection','en')})

def plan_month_label(month,l):
 year,first=map(int,PROGRESS['startMonth'].split('-'))
 offset=first-1+month-1;year+=offset//12
 return f'{PC[l]["month"]} {month} · {PC[l]["months_names"][offset%12]} {year}'

def render_modern_plan(l):
 c=PC[l];total=PLAN['totalMonths'];current=PROGRESS['currentMonth']
 def card_link(name):return a(ASSETS[name]['url'],esc(name))
 def stat(value,label):return f'<div><dt>{esc(label)}</dt><dd>{value}</dd></div>'
 overview=f'<header class="intro plan-intro"><div class="row-meta">{badge("archived",l)}<span>{dates(PLAN["generatedAt"][:10],l)}</span></div><p class="eyebrow">{esc(c["eyebrow"])}</p><h1>{esc(c["title"])}</h1><p>{esc(c["intro"])}</p><p>{esc(c["goal"])}</p></header>'
 overview+='<dl class="plan-stats">'+stat(money(PLAN['budgetPerMonth'],l),c['per_month'])+stat(total,c['months'])+stat(money(PLAN['totalSpendEur'],l),c['estimated_total'])+'</dl>'
 overview+=f'<aside class="note"><p>{esc(c["prices"])}</p><p>{esc(c["rules"])}</p></aside><p class="small">{esc(c["temporary_cost"])}: {money(PLAN["temporarySubstitutesCostEur"],l)} · {esc(c["remaining_budget"])}: {money(PLAN["months"][-1]["carryoverOutEur"],l)}</p>'
 overview+=f'<details class="plan-source"><summary>{esc(c["final"])} · 2 Glaring Fleshraker</summary><p>{esc(c["modification"])}</p><p>{a(PLAN["sourceList"]["url"],esc(c["source"]))} · {a(PLAN["sourceList"]["tournamentUrl"],esc(c["tournament"]))}</p></details>'
 progress=f'<section class="chapter plan-progress" id="progress"><h2>{esc(c["progress"])}</h2><p><strong>{esc(c["current"])}: {esc(plan_month_label(current,l))}</strong></p><label for="plan-progress">{PROGRESS["completedMonths"]} / {total} {esc(c["completed_months"])}</label><progress id="plan-progress" value="{PROGRESS["completedMonths"]}" max="{total}">{PROGRESS["completedMonths"]} / {total}</progress><p>{PROGRESS["purchasedCards"]} {esc(c["bought"])} · {esc(c["actual_spend"])}: {money(PROGRESS["actualSpendEur"],l)}</p><p class="small">{esc(c["status_note"])}</p></section>'
 jumps=[];months=[]
 for m in PLAN['months']:
  n=m['month'];label=plan_month_label(n,l)
  state=c['completed'] if n<=PROGRESS['completedMonths'] else c['current'] if n==current else c['planned']
  jumps.append(f'<li><a href="#month-{n}"'+(' aria-current="step"' if n==current else '')+f'><span>{n:02}</span><span>{esc(label.split(" · ")[1])}</span></a></li>')
  ledger='<dl class="plan-ledger">'+''.join(stat(money(m[key],l),c[word]) for key,word in [('budgetEur','budget'),('carryoverInEur','carry_in'),('availableEur','available'),('spendEur','spend'),('carryoverOutEur','carry_out')])+'</dl>'
  head=''.join(f'<th scope="col">{esc(c[k])}</th>' for k in ['qty','card','unit','subtotal'])
  rows=[]
  for x in m['purchases']:
   rows.append(f'<tr><td class="num">{x["qty"]}</td><th scope="row">{card_link(x["card"])}<span class="small plan-role">{esc(c["printing"])}: {esc(x["cheapestPrinting"])} · {esc(c["translations"][x["role"]])}</span></th><td class="num">{money(x["unitEur"],l)}</td><td class="num">{money(x["subtotalEur"],l)}</td></tr>')
  buys=f'<h3>{esc(c["buys"])}</h3><div class="plan-table-wrap" role="region" aria-label="{esc(c["buys"]+" · "+label,quote=True)}" tabindex="0"><table class="plan-table"><caption class="sr-only">{esc(c["buys"]+" · "+label)}</caption><thead><tr>{head}</tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
  boards=[]
  for board,key in [('mainboard','main'),('sideboard','side')]:
   entries=m[board];b={x['card']:x['qty'] for x in entries};board_label=f'{t(key,l)} · {sum(b.values())}'
   listing='<ul class="deck-list">'+''.join(f'<li><span class="quantity">{x["qty"]}</span><span>{card_link(x["card"])}'+(f'<span class="small plan-role">{esc(c["translations"][x["note"]])}</span>' if x.get('note') else '')+'</span></li>' for x in entries)+'</ul>'
   boards.append(f'<h3>{board_label}</h3>'+card_browser(b,l,board_label,listing))
  subs=('<h3>'+esc(c['substitutions'])+'</h3><ul>'+''.join('<li>'+esc(c['translations'][s])+'</li>' for s in m['substitutions'])+'</ul>') if m['substitutions'] else ''
  strength=m['strength'] if l=='it' else m['strength'].replace(',','.')
  months.append(f'<article class="plan-month" id="month-{n}"><div class="row-meta"><span>{esc(state)}</span><span>{esc(c["strength"])}: {esc(strength)}</span></div><h3 class="plan-month-title">{esc(label)}</h3><p>{esc(c["notes"][n-1])}</p>{ledger}<p class="small">{esc(c["target_cards"])}: {m["targetMainCardsInPlace"]}/60 · {m["targetSideCardsInPlace"]}/15</p><details class="plan-details"'+(' open' if n==current else '')+f'><summary>{esc(c["details"])} · 60 + 15</summary>{buys}{subs}'+''.join(boards)+'</details></article>')
 timeline=f'<section class="chapter" id="timeline"><h2>{esc(c["timeline"])}</h2><p class="small">{esc(c["strength_note"])}</p><nav aria-label="{esc(c["timeline"],quote=True)}"><ol class="plan-steps">'+''.join(jumps)+'</ol></nav>'+''.join(months)+'</section>'
 shell(l,ARCHIVE_PLAN,c['title'],archive_banner(l)+overview+progress+timeline,section='modern')

def archive_banner(l):
 c=EC[l]
 return f'<aside class="note plan-superseded"><p><strong>{esc(c["archive_title"])}</strong> {esc(c["archive_body"])}</p>{a(route(l,CURRENT_PLAN),esc(c["archive_cta"]),"button primary")}</aside>'

def plan_note(card,c,l):
 bits=[]
 if card.get('printing'):bits.append(esc(c['printing'])+': '+esc(card['printing']))
 if card.get('note'):bits.append(esc(c['card_notes'][card['note']]))
 alt=card.get('alt')
 if alt:bits.append(c['alt_note'].replace('{printing}',esc(alt['printing'])).replace('{unit}',money(alt['unitEur'],l)).replace('{total}',money(alt['totalEur'],l)))
 return f'<span class="small plan-role">{" · ".join(bits)}</span>' if bits else ''

def render_eldrazi_plan(l):
 c=EC[l]
 def stat(value,label):return f'<div><dt>{esc(label)}</dt><dd>{value}</dd></div>'
 def cols(keys,numeric):
  head=[]
  for k in keys:
   cls=' class="num"' if k in numeric else ''
   head.append(f'<th scope="col"{cls}>{esc(c[k])}</th>')
  return ''.join(head)
 def region(label,table):
  return f'<div class="plan-table-wrap" role="region" aria-label="{esc(label,quote=True)}" tabindex="0">{table}</div>'
 def board_table(entries,label):
  rows=[]
  for x in entries:
   owned=esc(c['yes']) if x.get('owned') is None else str(x['owned'])
   rows.append(f'<tr><td class="num">{x["qty"]}</td><th scope="row">{a(x["url"],esc(x["card"]))}{plan_note(x,c,l)}</th><td class="num">{owned}</td><td class="num">{x["missing"]}</td><td class="num">{money(x["estimateEur"],l)}</td></tr>')
  caption=f'{label} · {sum(x["qty"] for x in entries)}'
  table=f'<table class="plan-table"><caption class="sr-only">{esc(caption)}</caption><thead><tr>{cols(["qty","card","owned","missing","estimate"],{"owned","missing","estimate"})}</tr></thead><tbody>'+''.join(rows)+'</tbody></table>'
  return f'<h3>{esc(caption)}</h3>'+region(caption,table)
 actions=''.join(a('#'+key,esc(c[name]),'button primary' if i==0 else 'button') for i,(key,name) in enumerate([('list','list_link'),('timeline','timeline_link'),('changed','changed_link')]))
 overview=f'<header class="intro plan-intro"><p class="eyebrow">{esc(c["eyebrow"])}</p><h1>{esc(c["title"])}</h1><p>{esc(c["intro"])}</p><p>{esc(c["goal"])}</p><div class="actions">{actions}</div></header>'
 overview+='<dl class="plan-stats">'+stat(money(EPLAN['budgetPerMonth'],l),c['per_month'])+stat(esc(c['horizon_value']),c['months'])+stat(money(EPLAN['missingEstimateEur'],l),c['missing_label'])+'</dl>'
 overview+=f'<aside class="note"><p>{esc(c["prices"])}</p><p>{esc(c["rules"])}</p></aside><aside class="note"><p>{esc(c["watch_note"])}</p></aside>'
 progress=f'<section class="chapter plan-progress" id="progress"><h2>{esc(c["progress"])}</h2><p><strong>{esc(c["current"])}: {esc(c["stages"]["month-1"]["label"])}</strong></p><label for="plan-progress">{esc(c["progress_label"])}</label><progress id="plan-progress" value="{EPROGRESS["completedMonths"]}" max="{EPLAN["totalMonthsEstimate"]}">{EPROGRESS["completedMonths"]} / {EPLAN["totalMonthsEstimate"]}</progress><p>{EPROGRESS["purchasedCards"]} {esc(c["bought"])} · {esc(c["actual_spend"])}: {money(EPROGRESS["actualSpendEur"],l)}</p><p class="small">{esc(c["status_note"])} {esc(c["horizon_note"])}</p></section>'
 direction=f'<section class="chapter" id="direction"><h2>{esc(c["direction_title"])}</h2>'+''.join(f'<p>{esc(p)}</p>' for p in c['rationale'])+f'<h3>{esc(c["variant_title"])}</h3><p>{esc(c["variant"])}</p></section>'
 changed=f'<section class="chapter" id="changed"><h2>{esc(c["changed_title"])}</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in c['changed'])+'</ul>'+a(route(l,ARCHIVE_PLAN),esc(c['archive_link']),'button')+'</section>'
 totals=c['list_totals'].format(total=money(EPLAN['missingEstimateEur'],l),main=money(EPLAN['mainMissingEur'],l),side=money(EPLAN['sideMissingEur'],l),ugin=money(EPLAN['uginPlaysetEur'],l),trinisphere=money(EPLAN['trinisphereCopiesEur'],l))
 listing=f'<section class="chapter" id="list"><h2>{esc(c["list_title"])}</h2><p>{esc(c["list_note"])}</p><p>{esc(totals)}</p>'+board_table(EPLAN['boards']['mainboard'],t('main',l))+board_table(EPLAN['boards']['sideboard'],t('side',l))+'</section>'
 jumps=[];months=[]
 for s in EPLAN['stages']:
  meta=c['stages'][s['id']];here=EPROGRESS['currentMonth'] in s['months']
  state=c['completed'] if max(s['months'])<=EPROGRESS['completedMonths'] else c['current'] if here else c['planned']
  jumps.append(f'<li><a href="#{s["id"]}"'+(' aria-current="step"' if here else '')+f'><span>{esc(s["step"])}</span><span>{esc(meta["short"])}</span></a></li>')
  ledger=''
  if 'carryoverInEur' in s:
   available=_eur(s['budgetEur'])+_eur(s['carryoverInEur'])
   ledger='<dl class="plan-ledger">'+''.join(stat(money(val,l),c[word]) for val,word in [(s['budgetEur'],'budget'),(s['carryoverInEur'],'carry_in'),(available,'available'),(s['spendEur'],'spend'),(s['carryoverOutEur'],'carry_out')])+'</dl>'
  rows=[]
  for x in s['purchases']:
   rows.append(f'<tr><td class="num">{x["qty"]}</td><th scope="row">{a(x["url"],esc(x["card"]))}{plan_note(x,c,l)}</th><td class="num">{money(x["unitEur"],l)}</td><td class="num">{money(x["subtotalEur"],l)}</td></tr>')
  table=region(meta['label'],f'<table class="plan-table"><caption class="sr-only">{esc(meta["label"])}</caption><thead><tr>{cols(["qty","card","unit","subtotal"],set())}</tr></thead><tbody>'+''.join(rows)+'</tbody></table>')
  months.append(f'<article class="plan-month" id="{s["id"]}"><div class="row-meta"><span>{esc(state)}</span><span>{esc(c["estimated_spend"])}: {money(s["spendEur"],l)}</span></div><h3 class="plan-month-title">{esc(meta["label"])}</h3><p>{esc(meta["note"])}</p>{ledger}<h3>{esc(c["buys"])}</h3>{table}</article>')
 timeline=f'<section class="chapter" id="timeline"><h2>{esc(c["timeline_title"])}</h2><p>{esc(c["timeline_intro"])}</p><nav aria-label="{esc(c["timeline_title"],quote=True)}"><ol class="plan-steps">'+''.join(jumps)+'</ol></nav>'+''.join(months)+'</section>'
 sources=f'<section class="chapter" id="sources"><h2>{esc(c["sources_title"])}</h2><p>{esc(c["sources_intro"])}</p><ul>'+''.join(f'<li>{a(s["url"],esc(c["source_labels"][s["id"]]))} · {dates(s["date"],l)}</li>' for s in EPLAN['sources'])+'</ul></section>'
 shell(l,CURRENT_PLAN,c['title'],overview+progress+direction+changed+listing+timeline+sources,section='modern')

for l in ['it','en']:
 active=DECKS['mono-green-landfall'];cv=VERS[active['latest_version']]
 intro=f'<header class="intro home-intro"><h1>{t("home_title",l)}</h1><p>{t("home_intro",l)}</p></header>'
 feature=f'<section class="chapter"><div class="row-meta">{badge("active",l)}<span>Standard · 60 + 15</span></div><h2>Mono Green Landfall</h2><p>{esc(tx(active["summary"],l))}</p><div class="actions">{a(route(l,deckpath(active)),t("latest",l),"button primary")}{a(route(l,currentguidepath()),t("read_guide",l),"button")}</div></section>'
 upcoming_events=[e for e in H['events'] if e['status']=='planned' and e['date']>=H['updated']]
 upcoming=f'<section class="chapter"><h2>{t("upcoming",l)}</h2>{eventrow(upcoming_events[0],l)}</section>' if upcoming_events else ''
 latest=f'<section class="chapter"><h2>{t("recent",l)}</h2>'+''.join(eventrow(e,l) for e in H['events'][:3] if e['status']!='planned')+a(route(l,'journal'),t('journal',l)+' →')+'</section>'
 c=EC[l]
 modern=f'<section class="chapter"><div class="row-meta"><span>Modern · 60 + 15</span><span>{money(EPLAN["budgetPerMonth"],l)} / {esc(c["month"].lower())} · {esc(c["horizon"])}</span></div><h2>{esc(c["home_title"])}</h2><p>{esc(c["home_intro"])}</p>{a(route(l,lpath("modern",l)),esc(c["open_plan"]),"button primary")}</section>'
 home=shell(l,'',t('decks',l),intro+feature+modern+upcoming+latest)
 if l=='it':(DIST/'index.html').write_text(home)
 body=f'<header class="intro"><h1>{t("decks",l)}.</h1><p>{t("archive_intro",l)}</p></header><label class="filter-label" for="deck-filter">{t("filter_decks",l)}</label><select id="deck-filter" data-filter="decks">'+''.join(f'<option value="{k}">{t(k,l)}</option>' for k in ['all','active','archived','incomplete'])+'</select><div class="deck-archive">'+''.join(deckrow(d,l) for d in H['decks'])+'</div>'
 shell(l,'decks',t('decks',l),body,section='decks')
 shell(l,'journal',t('journal',l),f'<header class="intro"><h1>{t("journal",l)}.</h1><p>{t("journal_intro",l)}</p></header>'+''.join(eventrow(e,l) for e in H['events'])+f'<p class="small">{t("no_stats",l)}</p>',section='journal')
 torpor=VERS['mono-green-2026-10-01-torpor'];superseded={'it':'La lista del 10 dicembre 2026 sostituisce questo piano.','en':'The December 10, 2026 list replaces this plan.'}
 current=f'<article class="archive-row"><div class="row-meta"><span>{dates(torpor["date"],l)}</span><span>60 + 15</span></div><h2>{a(route(l,currentguidepath()),"Mono Green Landfall · Torpor Orb")}</h2><p>{esc(tx(torpor["note"],l))} {superseded[l]}</p><div class="actions">{a(route(l,currentguidepath()),t("read_guide",l),"button")}{a(route(l,versionpath(cv)),t("latest",l),"button primary")}</div></article>' if currentguidepath()!=guidepath() else ''
 shell(l,'guides',t('guides',l),f'<header class="intro"><h1>{t("guides",l)}.</h1><p>{t("guide_intro",l)}</p></header>'+current+f'<article class="archive-row"><div class="row-meta"><span>10 / 09 / 2026</span><span>60 + 15</span></div><h2>{a(route(l,guidepath()),"Mono Green Landfall · 10 / 09 / 2026")}</h2><p>{t("guide_sub",l)}</p><div class="actions">{a(route(l,guidepath()),t("read_guide",l),"button")}{a("/"+PDF[l],t("pdf",l),"button")}</div></article>',section='guides')
 for d in H['decks']:
  v=VERS[d['latest_version']];body=f'<p class="breadcrumb">{a(route(l,"decks"),t("decks",l))}</p><header class="intro"><div class="row-meta">{badge(d["status"],l)}<span>{esc(tx(d["format"],l))}</span></div><h1>{esc(d["name"])}</h1><p>{esc(tx(d["story"],l))}</p><div class="actions">{a(route(l,versionpath(v)),t("latest" if d["status"]=="active" else "latest_saved",l),"button primary")}'
  if d.get('guide'):body+=a(route(l,currentguidepath()),t('read_guide',l),'button')
  body+=a('#cards',CARD_COPY[l]['explore'],'button')
  body+='</div></header><section class="chapter" id="cards"><h2>'+CARD_COPY[l]['explore']+'</h2><h3>'+t('main',l)+'</h3>'+board_html(v['mainboard'],l,t('main',l))+'<h3>'+t('side',l)+'</h3>'+board_html(v['sideboard'],l,t('side',l))+'</section><section class="chapter"><h2>'+t('versions',l)+'</h2>'
  for vv in reversed(sortedversions(d['id'])):body+=f'<article class="version-row"><div class="row-meta"><time>{dates(vv["date"],l)}</time>{badge(vv["status"],l)}<span>{vv["counts"]["main"]} + {vv["counts"]["side"]}</span></div><h3>{a(route(l,versionpath(vv)),esc(tx(vv["label"],l)))}</h3><p>{esc(tx(vv["note"],l))}</p></article>'
  body+='</section><section class="chapter"><h2>'+t('sessions',l)+'</h2>';events=[e for e in H['events'] if e['deck_id']==d['id']];body+=''.join(eventrow(e,l) for e in events) if events else '<p>'+t('none_sessions',l)+'</p>';body+='</section>'
  if d['related']:body+='<section class="chapter"><h2>'+t('related',l)+'</h2>'+''.join(a(route(l,deckpath(DECKS[x])),esc(DECKS[x]['name']),'button') for x in d['related'])+'</section>'
  shell(l,deckpath(d),d['name'],body,section='decks',deck_id=d['id'])
 for v in VERS.values():
  d=DECKS[v['deck_id']];path=versionpath(v);note=esc(tx(v['note'],l));body=f'<p class="breadcrumb">{a(route(l,deckpath(d)),esc(d["name"]))}</p><header class="intro"><div class="row-meta"><time>{dates(v["date"],l)}</time>{badge(v["status"],l)}</div><h1 class="version-title">{esc(tx(v["label"],l))}</h1><p>{v["counts"]["main"]} + {v["counts"]["side"]} {t("counts_unit",l)}</p><aside class="note">{note}</aside>{a("/versions/"+v["id"]+".txt",t("download_list",l),"button")}</header>'
  if v.get('declared_counts') and v['declared_counts']!=v['counts']:body+=f'<aside class="note"><strong>{t("recorded_count",l)}:</strong> {v["counts"]["main"]}+{v["counts"]["side"]}<br/><strong>{t("source_count",l)}:</strong> {v["declared_counts"]["main"]}+{v["declared_counts"]["side"]}</aside>'
  body+=f'<section class="chapter"><h2>{t("compare",l)}</h2>{changes(v,l)}</section><section class="chapter" id="main"><h2>{t("main",l)} · {v["counts"]["main"]}</h2>{board_html(v["mainboard"],l,t('main',l))}</section><section class="chapter" id="side"><h2>{t("side",l)} · {v["counts"]["side"]}</h2>{board_html(v["sideboard"],l,t('side',l))}</section>'
  if d.get('guide') and v['id']=='mono-green-2026-10-01-torpor':body+=a(route(l,currentguidepath()),t('read_guide',l),'button')
  shell(l,path,tx(v['label'],l),body,section='decks',deck_id=d['id'])
 for e in H['events']:
  d=DECKS[e['deck_id']] if e.get('deck_id') else None
  place=esc(e['venue']) if e.get('venue') else ''
  place+=(' · ' if place else '')+esc(e['time']) if 'time' in e else ''
  body=f'<p class="breadcrumb">{a(route(l,"journal"),t("journal",l))}</p><header class="intro"><div class="row-meta"><time>{dates(e["date"],l)}</time>{badge(e["status"],l)}</div><h1 class="version-title">{esc(tx(e["title"],l))}</h1>'+(f'<p>{place}</p>' if place else '')+'<p>'+esc(tx(e['summary'],l))+'</p></header>'
  if e['result']:body+='<aside class="note">'+esc(tx(e['result'],l))+'</aside>'
  else:body+='<p class="small">'+t('no_result',l)+'</p>'
  if e['version_id']:
   vv=VERS[e['version_id']];body+='<section class="chapter"><h2>'+t('prepared_list' if e['version_relation']=='prepared' else 'played_list',l)+'</h2>'+a(route(l,versionpath(vv)),esc(tx(vv['label'],l)),'button')+'</section>'
  else:body+='<aside class="note">'+t('unknown_list',l)+'</aside>'
  if e['notes']:body+='<section class="chapter"><h2>'+t('notes',l)+'</h2>'+''.join('<p>'+esc(tx(x,l))+'</p>' for x in e['notes'])+'</section>'
  if d:body+=a(route(l,deckpath(d)),t('visit_deck',l)+': '+esc(d['name']),'button')
  shell(l,eventpath(e),tx(e['title'],l),body,section='journal',deck_id=d['id'] if d else None)
 render_guide(l)
 if currentguidepath()!=guidepath():render_current_guide(l)
 render_collection(l)
 render_eldrazi_plan(l)
 render_modern_plan(l)

(DIST/'versions').mkdir(exist_ok=True)
for v in VERS.values():(DIST/'versions'/(v['id']+'.txt')).write_text('Deck\n'+''.join(f'{q} {n}\n' for n,q in v['mainboard'].items())+'\nSideboard\n'+''.join(f'{q} {n}\n' for n,q in v['sideboard'].items()))
(DIST/'favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#130e0b"/><text x="10" y="45" font-family="Arial,sans-serif" font-size="44" font-weight="700" fill="#e9e4da">m<tspan fill="#6d8fad">.</tspan></text></svg>')
palette={'W':'#e5d8af','U':'#80b5e8','B':'#b6b2c4','R':'#ed887c','G':'#7fc49a','C':'#bec3c7'}
themes=[]
for colors in sorted({tuple(d['colors']) for d in H['decks']}):
 assert colors and all(c in palette for c in colors)
 shades=[palette[c] for c in colors];stripe=shades[0] if len(shades)==1 else 'linear-gradient(90deg,'+','.join(f'{color} {i*100/len(shades):g}% {(i+1)*100/len(shades):g}%' for i,color in enumerate(shades))+')'
 themes.append('.theme-'+''.join(colors).lower()+'{--accent:'+shades[0]+';--deck-stripe:'+stripe+'}')
(DIST/'style.css').write_text((P/'style.css').read_text()+(P/'hub.css').read_text()+(P/'cards.css').read_text()+(P/'moxie-collection.css').read_text()+(P/'jaack-moxie.css').read_text()+'\n'+'\n'.join(themes))
for name in ('theme.js','jaack.css','jaack.js'):shutil.copy2(P/'jaack-design-system'/name,DIST/name)
(DIST/'app.js').write_text((P/'app.js').read_text())
(DIST/'nav-menu.js').write_text((P/'nav-menu.js').read_text())
(DIST/'cards.js').write_text((P/'cards.js').read_text())
(DIST/'moxie-collection.js').write_text((P/'moxie-collection.js').read_text())
(DIST/'collection.json').write_text(json.dumps(COLL,ensure_ascii=False,separators=(',',':')))
shutil.copy2(P/'card-images.json',DIST/'card-images.json')
(DIST/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://moxie.jaack.me/sitemap.xml\n')
(DIST/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://moxie.jaack.me'+u+'</loc></url>' for u in ROUTES)+'</urlset>')
config={'version':2,'framework':None,'buildCommand':None,'outputDirectory':'.','headers':[{'source':'/(.*)','headers':[{'key':'X-Content-Type-Options','value':'nosniff'},{'key':'Referrer-Policy','value':'strict-origin-when-cross-origin'},{'key':'Cache-Control','value':'public, max-age=0, must-revalidate'}]}]};(DIST/'vercel.json').write_text(json.dumps(config,indent=2))
(P/'routes.json').write_text(json.dumps(list(ROUTES),indent=2));(P/'build-manifest.json').write_text(json.dumps({str(f.relative_to(DIST)):hashlib.sha256(f.read_bytes()).hexdigest() for f in DIST.rglob('*') if f.is_file() and '.vercel' not in f.parts},indent=2,sort_keys=True)+'\n')
print('Built',len(ROUTES),'localized pages;',len(VERS),'versions;',len(H['events']),'journal entries; IT + EN guides and PDFs; collection of',COLL['totals']['cards'],'cards')
