"""Regression tests for locale parity, immutable history and public routes."""
import unittest,json,hashlib,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
P=Path(__file__).resolve().parent;D=P/'dist'
class Doc(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.links=[];self.lang=None;self.hands=0;self.languages=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang')
  if a.get('id'):self.ids.append(a['id'])
  if tag=='a':
   self.links.append(a.get('href',''))
   if 'data-language' in a:self.languages.append(a.get('href'))
  if tag=='details' and a.get('class')=='hand':self.hands+=1
class HubTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.routes=json.loads((P/'routes.json').read_text());cls.hub=json.loads((P/'data/hub.json').read_text());cls.versions={f.stem:json.loads(f.read_text()) for f in (P/'data/versions').glob('*.json')}
 def test_every_page_has_equivalent_languages(self):
  self.assertEqual(len(self.routes),62)
  # Localized slugs: the collection lives at /it/collezione/ and /en/collection/.
  slug={'it':{'collection/':'collezione/'},'en':{'collezione/':'collection/'}}
  local=lambda l,rest:slug[l].get(rest,rest)
  self.assertEqual({local('en',x[4:]) for x in self.routes if x.startswith('/it/')},{x[4:] for x in self.routes if x.startswith('/en/')})
  for route in self.routes:
   page=Doc();page.feed((D/route.lstrip('/')/'index.html').read_text());self.assertEqual(page.lang,route.split('/')[1]);self.assertEqual(len(page.languages),2)
   self.assertEqual(set(page.languages),{'/it/'+local('it',route[4:]),'/en/'+local('en',route[4:])})
 def test_internal_links_resolve(self):
  for route in self.routes+['/']:
   f=D/route.lstrip('/')/'index.html';page=Doc();page.feed(f.read_text());self.assertEqual(len(page.ids),len(set(page.ids)),route)
   for link in page.links:
    u=urlsplit(link)
    if u.scheme or u.netloc:continue
    target=D/u.path.lstrip('/') if u.path else f
    if target.is_dir():target=target/'index.html'
    self.assertTrue(target.is_file(),(route,link))
    if u.fragment:
     dest=Doc();dest.feed(target.read_text());self.assertIn(unquote(u.fragment),dest.ids,(route,link))
 def test_translation_identity(self):
  it=json.loads((P/'guide.json').read_text());en=json.loads((P/'guide.en.json').read_text());self.assertEqual(it['deck'],en['deck']);self.assertEqual(it['plans'],en['plans']);self.assertEqual(len(en['pages']),24)
  for a,b in zip(it['pages'],en['pages']):
   self.assertEqual(a['key'],b['key']);self.assertEqual([x[0] for x in a['blocks']],[x[0] for x in b['blocks']])
   for x,y in zip(a['blocks'],b['blocks']):
    if x[0]=='row':self.assertEqual(x,y)
    if x[0]=='ref':self.assertEqual(x[1][1],y[1][1])
  for a,b in zip(it['hands'],en['hands']):self.assertEqual(a['id'],b['id']);self.assertEqual(a['cards'],b['cards']);self.assertEqual(a.get('bottom'),b.get('bottom'))
  for lang in ['it','en']:
   p=Doc();p.feed((D/lang/'guides/mono-green-landfall/index.html').read_text());self.assertEqual(p.hands,12)
 def test_snapshots_and_events_remain_honest(self):
  hashes=json.loads((P/'data/versions.sha256.json').read_text())
  for n,h in hashes.items():self.assertEqual(hashlib.sha256((P/'data/versions'/n).read_bytes()).hexdigest(),h)
  upcoming=next(e for e in self.hub['events'] if e['status']=='planned');self.assertIsNone(upcoming['result']);self.assertEqual(upcoming['version_relation'],'prepared');self.assertIn(upcoming['version_id'],self.versions)
  march=next(e for e in self.hub['events'] if e['id']=='fnm-2026-03-13');self.assertIsNone(march['version_id'])
  for lang in ['it','en']:self.assertNotIn('/versions/mono-green-2026-09-10',(D/lang/'journal/fnm-2026-03-13/index.html').read_text())
  spider=self.versions['arachnid-blitz-2025-12-21'];self.assertEqual(spider['counts']['main'],61);self.assertEqual(spider['declared_counts']['main'],63)
  for v in self.versions.values():
   self.assertEqual(sum(v['mainboard'].values()),v['counts']['main']);self.assertEqual(sum(v['sideboard'].values()),v['counts']['side'])
 def test_reality_fracture_report_is_public_without_invented_decklist(self):
  event=next(e for e in self.hub['events'] if e['id']=='reality-fracture-prerelease-2026-09-25')
  self.assertEqual(event['date'],'2026-09-25')
  self.assertEqual(event['status'],'reported')
  self.assertIsNone(event['deck_id'])
  self.assertIsNone(event['version_id'])
  for lang,result in [('it','2 vittorie, 3 sconfitte'),('en','2 wins, 3 losses')]:
   path='/journal/reality-fracture-prerelease-2026-09-25/'
   page=(D/lang/path.lstrip('/')/'index.html').read_text()
   self.assertIn(result,page)
   self.assertIn('Arcane Amphisbaena',page)
   self.assertIn('Ghalta the Unstoppable',page)
   self.assertNotIn('/decks/mono-green-landfall',page)
   self.assertIn(path,(D/lang/'journal/index.html').read_text())
 def test_public_boundary_and_language_copy(self):
  for f in D.rglob('*'):
   if not f.is_file() or '.vercel' in f.parts:continue
   self.assertNotIn(f.suffix,['.py','.env','.jsonl'])
   if f.suffix in ['.html','.js','.css','.txt']:self.assertNotRegex(f.read_text(),r'/Users/|API_KEY|access_token|collection\.csv|purchases\.json')
  self.assertIn('I mazzi, e quello',(D/'it/index.html').read_text());self.assertIn('Decks, and what',(D/'en/index.html').read_text())
  for f in (D/'en').rglob('*.html'):self.assertNotRegex(f.read_text(),r'Nessun risultato|Lista preparata per la serata|DENTRO:|FUORI:|Torna all’inizio|Mostra gli esempi')
 def test_torpor_update_preserves_history_and_updates_active_routes(self):
  old=self.versions['mono-green-2026-09-10-warg'];new=self.versions['mono-green-2026-10-01-torpor']
  self.assertEqual(new['mainboard'],old['mainboard'])
  self.assertEqual(new['sideboard'].get('Torpor Orb'),2)
  self.assertNotIn('Warg Tactics',new['sideboard'])
  self.assertEqual({n:q for n,q in new['sideboard'].items() if n!='Torpor Orb'},{n:q for n,q in old['sideboard'].items() if n!='Warg Tactics'})
  self.assertEqual(old['sideboard']['Warg Tactics'],2)
  deck=next(d for d in self.hub['decks'] if d['id']=='mono-green-landfall')
  self.assertEqual(deck['latest_version'],'mono-green-2026-12-10b')
  self.assertNotEqual(deck['latest_version'],new['id'])
  event=next(e for e in self.hub['events'] if e['id']=='torpor-orb-update-2026-10-01')
  self.assertEqual((event['version_id'],event['status'],event['version_relation']),(new['id'],'preparation','prepared'))
  self.assertIsNone(event['result'])
  for lang in ['it','en']:
   url=f'/{lang}/{deck["guide_path"]}/';guide=(D/lang/deck['guide_path']/'index.html').read_text()
   self.assertIn('Sunderflock',guide)
   self.assertIn('Summon: Esper Maduin',guide)
   self.assertIn('/versions/'+new['id']+'.txt',guide)
   for page in ['index.html','decks/mono-green-landfall/index.html','guides/index.html','guides/mono-green-landfall/index.html']:
    self.assertIn(url,(D/lang/page).read_text())
 def test_star_trek_prerelease_2026_11_07(self):
  ids=[e['id'] for e in self.hub['events']]
  self.assertEqual(ids.count('star-trek-prerelease-2026-11-07'),1)
  event=next(e for e in self.hub['events'] if e['id']=='star-trek-prerelease-2026-11-07')
  self.assertEqual((event['id'],event['date'],event['status'],event['venue']),('star-trek-prerelease-2026-11-07','2026-11-07','reported','Golden Store Talenti'))
  self.assertIsNone(event['deck_id']);self.assertIsNone(event['version_id']);self.assertEqual(event['version_relation'],'unknown')
  self.assertEqual(self.hub['updated'],'2026-12-10')
  paragraphs=[
   'Al Golden Store Talenti ho chiuso con un pareggio 1-1, due sconfitte per 0-2 e un bye nell’ultimo turno.',
   'Ho costruito un bianco-blu-nero attorno a Regina Borg, Odio Ereditario (Trio di Sen), puntando su artefatti e astronavi. Ripensandoci, nei tre colori avevo poche carte davvero forti, mentre avevo lasciato fuori 4–5 rare verdi. Avrei potuto esplorare verde-bianco o verde-bianco-blu; quattro colori mi sembravano troppo diluiti.',
   'Per il prossimo sealed voglio partire dalle rare del pool, senza scegliere subito la carta attorno a cui costruire. Questa volta verde-bianco mi sembrava la scelta più pulita.',
  ]
  self.assertEqual(event['title']['it'],'Prerelease Star Trek — 7 novembre 2026')
  self.assertEqual(event['summary']['it'],paragraphs[0])
  self.assertEqual([n['it'] for n in event['notes']],paragraphs[1:])
  self.assertIn('Regina Borg, Odio Ereditario (Trio di Sen)',event['notes'][0]['it'])
  self.assertNotIn('Borg Queen',event['notes'][0]['it'])
  self.assertIn('Borg Queen (Sen Triplets)',event['notes'][0]['en'])
  self.assertNotIn('Odio Ereditario',event['notes'][0]['en'])
  joined=' '.join([event['title']['it'],event['title']['en'],event['result']['it'],event['result']['en'],event['summary']['it'],event['summary']['en']]+[x['it']+' '+x['en'] for x in event['notes']])
  self.assertNotIn('Commander',joined);self.assertNotIn('notion',joined.lower());self.assertNotRegex(joined,r'https?://')
  path='/journal/star-trek-prerelease-2026-11-07/'
  expected={
   'it':paragraphs+['Prerelease Star Trek — 7 novembre 2026','Pareggio 1-1, due sconfitte 0-2, bye nell’ultimo turno'],
   'en':['Star Trek prerelease — November 7, 2026','At Golden Store Talenti I finished with a 1-1 draw, two 0-2 losses, and a bye in the last round.','I built a white-blue-black deck around Borg Queen (Sen Triplets), focusing on artifacts and spaceships.','I had left out 4–5 green rares.','For the next Sealed I want to start from the rares in the pool','This time green-white seemed the cleanest choice.','1-1 draw, two 0-2 losses, bye in the last round'],
  }
  for lang in ['it','en']:
   page=(D/lang/path.lstrip('/')/'index.html').read_text()
   for text in expected[lang]:self.assertIn(text,page)
   self.assertEqual(page.count(paragraphs[0] if lang=='it' else 'At Golden Store Talenti I finished'),1)
   self.assertNotIn('Commander',page);self.assertNotIn('/versions/',page);self.assertNotIn('deck-theme',page);self.assertNotIn('notion',page.lower())
   self.assertNotIn('Vai al mazzo' if lang=='it' else 'View deck',page)
   self.assertEqual((D/lang/'journal/index.html').read_text().count(path),1)
   self.assertIn(path,(D/lang/'index.html').read_text())
 def test_november_27_list_replaces_october_1(self):
  new=self.versions['mono-green-2026-11-27'];old=self.versions['mono-green-2026-10-01-torpor']
  self.assertEqual((new['date'],new['status'],new['counts']['main'],new['counts']['side']),('2026-11-27','current',60,15))
  self.assertEqual(sum(new['mainboard'].values()),60);self.assertEqual(sum(new['sideboard'].values()),15)
  self.assertEqual(new['mainboard'],{'Ba Sing Se':3,'Demolition Field':1,'Earthbender Ascension':4,'Escape Tunnel':3,'Esper Origins // Summon: Esper Maduin':2,'Fabled Passage':4,'Forest':14,'Hard-Hitting Question':2,'Icetill Explorer':3,'Llanowar Elves':4,'Mightform Harmonizer':3,'Mossborn Hydra':3,'Pick Your Poison':2,'Sapling Nursery':3,"Sazh's Chocobo":4,'Shared Roots':2,'Torpor Orb':2,'Warg Tactics':1})
  self.assertEqual(new['sideboard'],{"Archdruid's Charm":2,'Common Goal':1,'Esper Origins // Summon: Esper Maduin':1,'Glorious Decay':2,'Leatherhead, Swamp Stalker':3,'Lumbering Worldwagon':1,'Ouroboroid':1,'Sandman, Shifting Scoundrel':1,'Sapling Nursery':1,'Soul-Guide Lantern':1,'Warg Tactics':1})
  for name in ["Meltstrider's Resolve",'Elven Passage','Surrak, Elusive Hunter','Webstrike Elite']:
   self.assertNotIn(name,new['mainboard']);self.assertNotIn(name,new['sideboard'])
  self.assertNotIn('Lumbering Worldwagon',new['mainboard']);self.assertNotIn('Ouroboroid',new['mainboard'])
  self.assertEqual((new['sideboard']['Lumbering Worldwagon'],new['sideboard']['Ouroboroid']),(1,1))
  self.assertEqual(old['status'],'current');self.assertIn('mono-green-2026-10-01-torpor',self.hub['version_ids'])
  self.assertEqual([e['id'] for e in self.hub['events']],['league-talenti-2026-12-11','star-trek-prerelease-2026-11-07','league-talenti-2026-10-16','torpor-orb-update-2026-10-01','reality-fracture-prerelease-2026-09-25','galactus-2026-09-11','galactus-preparation-2026-09-10','fnm-2026-03-13'])
  self.assertIn('1° ottobre',new['note']['it']);self.assertIn('October 1, 2026',new['note']['en'])
  deck=next(d for d in self.hub['decks'] if d['id']=='mono-green-landfall')
  self.assertIn(new['id'],self.hub['version_ids'])
  self.assertNotEqual(deck['latest_version'],new['id'])
  for lang,when in [('it','27 nov 2026'),('en','Nov 27, 2026')]:
   page=(D/lang/'decks/mono-green-landfall/index.html').read_text()
   version=(D/lang/'decks/mono-green-landfall/versions/mono-green-2026-11-27/index.html').read_text()
   self.assertIn(when,page);self.assertIn('/versions/mono-green-2026-11-27/',page);self.assertIn('/versions/mono-green-2026-10-01-torpor/',page)
   self.assertIn('60 + 15',version);self.assertIn('1° ottobre 2026' if lang=='it' else 'Replaces the October 1, 2026 list',version)
   boards=[json.loads(b) for b in re.findall(r'<script type="application/json" class="card-data">(.*?)</script>',version)]
   self.assertEqual([sum(c['quantity'] for c in b) for b in boards],[60,15])
   names={c['name'] for b in boards for c in b}
   for card in ['Hard-Hitting Question','Pick Your Poison','Glorious Decay',"Archdruid's Charm",'Sandman, Shifting Scoundrel','Warg Tactics','Torpor Orb','Lumbering Worldwagon','Ouroboroid']:self.assertIn(card,names)
   for card in ["Meltstrider's Resolve",'Elven Passage','Surrak, Elusive Hunter','Webstrike Elite']:self.assertNotIn(card,names)
 def test_december_10_list_replaces_november_27(self):
  new=self.versions['mono-green-2026-12-10'];old=self.versions['mono-green-2026-11-27']
  self.assertEqual((new['date'],new['status'],new['counts']['main'],new['counts']['side']),('2026-12-10','current',60,15))
  self.assertEqual(sum(new['mainboard'].values()),60);self.assertEqual(sum(new['sideboard'].values()),15)
  expected=dict(old['mainboard']);self.assertEqual(expected.pop('Torpor Orb'),2);expected['Karn, Argent Defender']=2
  self.assertEqual(new['mainboard'],expected)
  self.assertEqual(new['sideboard'],old['sideboard'])
  self.assertNotIn('Torpor Orb',new['mainboard']);self.assertNotIn('Torpor Orb',new['sideboard'])
  self.assertEqual(old['status'],'current');self.assertIn(old['id'],self.hub['version_ids']);self.assertIn(new['id'],self.hub['version_ids']);self.assertNotEqual(self.hub['version_ids'][0],new['id'])
  self.assertIn('Karn, Argent Defender al posto di 2 Torpor Orb (stesso effetto statico, non tocca il landfall)',new['note']['it'])
  self.assertIn('Karn, Argent Defender replaces 2 Torpor Orb (same static effect, does not affect landfall)',new['note']['en'])
  self.assertIn('27 novembre',new['note']['it']);self.assertIn('November 27, 2026',new['note']['en'])
  deck=next(d for d in self.hub['decks'] if d['id']=='mono-green-landfall')
  self.assertNotEqual(deck['latest_version'],new['id'])
  self.assertEqual(self.hub['updated'],'2026-12-10')
  for lang,when in [('it','10 dic 2026'),('en','Dec 10, 2026')]:
   page=(D/lang/'decks/mono-green-landfall/index.html').read_text()
   version=(D/lang/'decks/mono-green-landfall/versions/mono-green-2026-12-10/index.html').read_text()
   self.assertIn(when,page);self.assertIn('/versions/mono-green-2026-12-10/',page);self.assertIn('/versions/mono-green-2026-11-27/',page)
   self.assertIn('60 + 15',version);self.assertIn('Karn, Argent Defender al posto di 2 Torpor Orb' if lang=='it' else 'Karn, Argent Defender replaces 2 Torpor Orb',version)
   boards=[json.loads(b) for b in re.findall(r'<script type="application/json" class="card-data">(.*?)</script>',version)]
   self.assertEqual([sum(c['quantity'] for c in b) for b in boards],[60,15])
   main={c['name']:c['quantity'] for c in boards[0]};side={c['name']:c['quantity'] for c in boards[1]}
   self.assertEqual(main,new['mainboard']);self.assertEqual(side,new['sideboard'])
   self.assertEqual(main['Karn, Argent Defender'],2);self.assertNotIn('Torpor Orb',main);self.assertNotIn('Torpor Orb',side)
 def test_december_10_photo_list_replaces_earlier_december_10(self):
  new=self.versions['mono-green-2026-12-10b'];old=self.versions['mono-green-2026-12-10']
  self.assertEqual((new['date'],new['status'],new['counts']['main'],new['counts']['side']),('2026-12-10','current',60,15))
  self.assertEqual(sum(new['mainboard'].values()),60);self.assertEqual(sum(new['sideboard'].values()),15)
  expected=dict(old['mainboard']);self.assertEqual(expected.pop('Shared Roots'),2);self.assertEqual(expected.pop('Warg Tactics'),1)
  expected['Icetill Explorer']=4;expected['Sapling Nursery']=2;expected['Carnivorous Cultivator // Enroot']=3
  self.assertEqual(new['mainboard'],expected)
  side=dict(old['sideboard']);self.assertEqual(side.pop('Ouroboroid'),1);side['Sapling Nursery']=2
  self.assertEqual(new['sideboard'],side)
  self.assertEqual(new['sideboard']['Warg Tactics'],1)
  self.assertNotIn('Shared Roots',new['mainboard']);self.assertNotIn('Shared Roots',new['sideboard'])
  self.assertNotIn('Warg Tactics',new['mainboard']);self.assertNotIn('Ouroboroid',new['mainboard']);self.assertNotIn('Ouroboroid',new['sideboard'])
  self.assertEqual(old['status'],'current');self.assertIn(old['id'],self.hub['version_ids']);self.assertEqual(self.hub['version_ids'][0],new['id'])
  self.assertEqual(new['note']['it'],'Lista aggiornata dalle foto del mazzo: +3 Carnivorous Cultivator, 4ª Icetill Explorer; fuori Shared Roots, Warg Tactics dal main e Ouroboroid dalla side; una Sapling Nursery passa in side.')
  self.assertEqual(new['note']['en'],'Updated from deck photos: +3 Carnivorous Cultivator, 4th Icetill Explorer; Shared Roots and main Warg Tactics out, Ouroboroid out of the side; one Sapling Nursery moves to the side.')
  deck=next(d for d in self.hub['decks'] if d['id']=='mono-green-landfall')
  self.assertEqual(deck['latest_version'],new['id'])
  self.assertEqual(self.hub['updated'],'2026-12-10')
  for lang,previous in [('it','Rispetto alla versione precedente'),('en','Compared with the previous version')]:
   page=(D/lang/'decks/mono-green-landfall/index.html').read_text()
   version=(D/lang/'decks/mono-green-landfall/versions/mono-green-2026-12-10b/index.html').read_text()
   self.assertIn('10 dic 2026' if lang=='it' else 'Dec 10, 2026',page)
   self.assertIn('/versions/mono-green-2026-12-10b/',page);self.assertIn('/versions/mono-green-2026-12-10/',page)
   self.assertIn('60 + 15',version);self.assertIn(new['note'][lang],version)
   href=f'/{lang}/decks/mono-green-landfall/versions/mono-green-2026-12-10/'
   self.assertIn(f'{previous}: <a class="" href="{href}">',version)
   self.assertIn('+3 Carnivorous Cultivator // Enroot, +1 Icetill Explorer',version)
   self.assertIn('−1 Sapling Nursery, −2 Shared Roots, −1 Warg Tactics',version)
   self.assertIn('+1 Sapling Nursery',version);self.assertIn('−1 Ouroboroid',version)
   boards=[json.loads(b) for b in re.findall(r'<script type="application/json" class="card-data">(.*?)</script>',version)]
   self.assertEqual([sum(c['quantity'] for c in b) for b in boards],[60,15])
   main={c['name']:c['quantity'] for c in boards[0]};sideboard={c['name']:c['quantity'] for c in boards[1]}
   self.assertEqual(main,new['mainboard']);self.assertEqual(sideboard,new['sideboard'])
   self.assertEqual((main['Carnivorous Cultivator // Enroot'],main['Icetill Explorer'],main['Sapling Nursery']),(3,4,2))
   self.assertEqual(sideboard['Sapling Nursery'],2);self.assertEqual(sideboard['Warg Tactics'],1)
 def test_league_report_2026_10_16(self):
  event=next(e for e in self.hub['events'] if e['id']=='league-talenti-2026-10-16');self.assertEqual((event['id'],event['date'],event['status']),('league-talenti-2026-10-16','2026-10-16','reported'))
  self.assertEqual((event['version_id'],event['version_relation']),('mono-green-2026-10-01-torpor','played'))
  self.assertEqual(len(event['notes']),4)
  for lang in ['it','en']:
   page=(D/lang/'journal/league-talenti-2026-10-16/index.html').read_text()
   for text in ['Golden Store Talenti','Sunderflock','Icetill Explorer','/versions/mono-green-2026-10-01-torpor/']:self.assertIn(text,page)
   self.assertIn('/journal/league-talenti-2026-10-16/',(D/lang/'journal/index.html').read_text())
 def test_league_report_2026_12_11(self):
  event=next(e for e in self.hub['events'] if e['id']=='league-talenti-2026-12-11')
  self.assertEqual(self.hub['events'][0]['id'],event['id'])
  self.assertEqual((event['date'],event['venue'],event['status'],event['deck_id'],event['version_id'],event['version_relation']),('2026-12-11','Golden Store Talenti','reported','mono-green-landfall','mono-green-2026-12-10b','played'))
  self.assertEqual(event['result'],{'it':'1 vittoria, 2 sconfitte','en':'1 win, 2 losses'})
  self.assertEqual(event['title'],{'it':'Lega Standard al Golden Store Talenti — 11 dicembre','en':'Standard league at Golden Store Talenti — December 11'})
  self.assertEqual(event['summary']['it'],'Tre round di lega Standard: ho perso il primo, vinto il secondo e perso il terzo, chiudendo 1–2. Era la prima serata con la lista del 10 dicembre (12-10b), quella con i due Karn, Argent Defender nel main.')
  self.assertEqual(event['summary']['en'],'Three rounds of Standard league: I lost the first, won the second and lost the third, finishing 1–2. It was the first night with the December 10 list (12-10b), the one with the two Karn, Argent Defender in the main deck.')
  notes={
   'it':[
    'Primo round, perso 2–0 contro 4c control.',
    'Secondo round, vinto 2–1, di nuovo contro 4c control. Ho vinto perché l’avversario non ha trovato Jeskai Revelation entro il turno 7.',
    'Terzo round, perso 2–0 contro una versione di Izzet Prowess.',
    'I due Karn, Argent Defender sono serviti a poco contro questi matchup.',
    'Il problema: le terre',
    'Il problema principale è stato pescare poche terre: in 4 partite su 7, dal turno tre in poi sono rimasto fermo a due terre, e così Earthbender Ascension e altre carte sono rimaste bloccate in mano.',
    'Eppure la 12-10b di terre ne ha già 25 su 60: 14 Forest, 4 Fabled Passage, 3 Ba Sing Se, 3 Escape Tunnel e 1 Demolition Field, più 4 Llanowar Elves.',
    'Cosa provo a cambiare',
    'Tre idee, tutte con carte che ho già in collezione, quindi a costo zero:',
    'Bushwhack (priorità alta, circa €0,12, ne ho 3 foil): per un mana cerca una Forest, oppure fa combattere una creatura. Al posto delle 2 Sapling Nursery del main.',
    'Shared Roots (priorità media, circa €0,52, ne ho 4): per due mana mette una terra base in campo, quindi rampa e landfall nello stesso turno.',
    'Una 26ª terra (priorità bassa): la quarta Escape Tunnel al posto di una Esper Origins, solo se le prime due non bastano.',
   ],
   'en':[
    'Round one, lost 2–0 to 4c control.',
    'Round two, won 2–1, again against 4c control. I won because my opponent did not find Jeskai Revelation by turn 7.',
    'Round three, lost 2–0 to a version of Izzet Prowess.',
    'The two Karn, Argent Defender did little against these matchups.',
    'The problem: lands',
    'The main problem was not drawing lands: in 4 of 7 games I was stuck on two lands from turn three onward, which locked Earthbender Ascension and other cards in my hand.',
    'And 12-10b already runs 25 lands in 60: 14 Forest, 4 Fabled Passage, 3 Ba Sing Se, 3 Escape Tunnel and 1 Demolition Field, plus 4 Llanowar Elves.',
    'What I’ll try',
    'Three ideas, all with cards I already own, so at zero cost:',
    'Bushwhack (high priority, about €0.12, I have 3 foil): one mana to fetch a Forest, or a fight. In place of the 2 Sapling Nursery in the main deck.',
    'Shared Roots (medium priority, about €0.52, I have 4): two mana to put a basic land onto the battlefield, so ramp and landfall in the same turn.',
    'A 26th land (low priority): the fourth Escape Tunnel instead of one Esper Origins, only if the first two aren’t enough.',
   ],
  }
  self.assertEqual([n['it'] for n in event['notes']],notes['it'])
  self.assertEqual([n['en'] for n in event['notes']],notes['en'])
  joined=' '.join([event['title']['it'],event['title']['en'],event['result']['it'],event['result']['en'],event['summary']['it'],event['summary']['en']]+[x['it']+' '+x['en'] for x in event['notes']])
  self.assertNotIn('notion',joined.lower());self.assertNotRegex(joined,r'https?://')
  path='/journal/league-talenti-2026-12-11/'
  for lang in ['it','en']:
   page=(D/lang/path.lstrip('/')/'index.html').read_text()
   last=-1
   for text in [event['title'][lang],event['summary'][lang],event['result'][lang]]+notes[lang]:
    i=page.find(text);self.assertGreater(i,last,text);last=i
   self.assertIn('/versions/mono-green-2026-12-10b/',page)
   self.assertIn('Lista usata nella serata' if lang=='it' else 'List used in this session',page)
   self.assertEqual((D/lang/'journal/index.html').read_text().count(path),1)
   self.assertIn(path,(D/lang/'index.html').read_text())
   self.assertIn(path,(D/lang/'decks/mono-green-landfall/index.html').read_text())
 def test_deck_color_themes(self):
  for lang in ['it','en']:
   for slug,theme in [('mono-green-landfall','theme-g'),('bending-aggro','theme-rg'),('arachnid-blitz','theme-gu')]:
    self.assertIn('class="deck-theme '+theme+'"',(D/lang/'decks'/slug/'index.html').read_text())
   self.assertIn('class="deck-theme theme-g"',(D/lang/'guides/mono-green-landfall/index.html').read_text())
   self.assertNotIn('class="deck-theme',(D/lang/'index.html').read_text())
  css=(D/'style.css').read_text()+(D/'jaack.css').read_text()
  self.assertIn('--jk-bg:#130e0b',css)
  self.assertIn('--jk-accent:#6d8fad',css)
  self.assertIn('.theme-rg{--accent:#ed887c;--deck-stripe:linear-gradient(90deg,#ed887c 0% 50%,#7fc49a 50% 100%)}',css)
  self.assertNotIn('#184936',css)
 def test_header_menu_on_every_localized_page(self):
  for route in self.routes:
   page=(D/route.lstrip('/')/'index.html').read_text()
   self.assertEqual(page.count('id="hub-menu"'),1,route)
   self.assertIn('<div class="hub-tools" id="hub-menu">',page)
   self.assertIn('<button class="nav-menu-toggle" type="button" aria-expanded="false" aria-controls="hub-menu">Menu</button>',page)
   self.assertIn('<script src="/nav-menu.js" defer></script>',page)
  self.assertEqual((D/'nav-menu.js').read_bytes(),(P/'nav-menu.js').read_bytes())
  self.assertIn('fill="#130e0b"',(D/'favicon.svg').read_text())
  self.assertIn('fill="#e9e4da"',(D/'favicon.svg').read_text())
  self.assertIn('fill="#6d8fad"',(D/'favicon.svg').read_text())
 def test_legacy_pdf_and_downloads(self):
  for pdf in ['mono-green-landfall-galactus-11-settembre-2026.pdf','mono-green-landfall-galactus-11-september-2026-en.pdf']:
   self.assertEqual((D/pdf).read_bytes()[:5],b'%PDF-')
  for v in self.versions.values():self.assertTrue((D/'versions'/(v['id']+'.txt')).is_file())
 def test_theme_switch_hides_only_the_other_language_and_preserves_mobile_labels(self):
  css=(D/'style.css').read_text()
  self.assertRegex(css,r'html\[lang="it"\] \.jk-thsw \.lang-en,\s*html\[lang="en"\] \.jk-thsw \.lang-it\s*\{\s*display:\s*none;\s*\}')
  utility=re.search(r'\.visually-hidden\s*\{([^}]+)\}',css).group(1)
  self.assertIn('position: absolute;',utility)
  self.assertIn('clip-path: inset(50%);',utility)
  self.assertNotRegex(utility,r'display:\s*none|visibility:\s*hidden')
  shared=(D/'jaack.css').read_text()
  self.assertRegex(shared,r'@media \(max-width:760px\).*?\.jk-thsw \.l\{display:inline;position:absolute;[^}]*clip-path:inset\(50%\)')
  self.assertNotRegex(css+shared,r'\.jk-thsw \.l\s*\{[^}]*display:\s*none')
if __name__=='__main__':unittest.main()
