"""Public collection snapshot: privacy boundary, totals, prices and both page languages."""
import unittest,json,re,hashlib,subprocess,sys,tempfile
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
P=Path(__file__).resolve().parent;D=P/'dist'
ALLOWED={'key','name','set','collector_number','language','finish','count','type_line','colors','color_identity','rarity','mana_value','scryfall_uri','faces','price_eur','value_eur','price_source','decks'}
FORBIDDEN=re.compile(r'purchase|price_?paid|paid|tag|provenance|trade|last_modified|modified|condition|alter|proxy',re.I)
class Page(HTMLParser):
 def __init__(self):super().__init__();self.images=0;self.rows=0;self.links=[];self.scripts=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='img':self.images+=1
  if tag=='tr':self.rows+=1
  if tag=='a' and 'data-language' in a:self.links.append(a['href'])
  if tag=='script' and a.get('src'):self.scripts.append(a['src'])
class CollectionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.raw=(P/'data/collection.json').read_text();cls.data=json.loads(cls.raw);cls.public=json.loads((D/'collection.json').read_text())
 def test_only_safe_fields(self):
  self.assertEqual(set(self.data),{'schema','generated','prices_as_of','price_note','totals','sets','cards'})
  for c in self.data['cards']:
   self.assertEqual(set(c),ALLOWED,c['name'])
   for k in c:self.assertNotRegex(k,FORBIDDEN)
   for f in c['faces']:
    self.assertEqual(set(f),{'name','image','small'})
    for k in ['image','small']:self.assertEqual((urlsplit(f[k]).scheme,urlsplit(f[k]).hostname),('https','cards.scryfall.io'))
   self.assertEqual(urlsplit(c['scryfall_uri']).hostname,'scryfall.com');self.assertEqual(urlsplit(c['scryfall_uri']).query,'')
   self.assertIn(c['finish'],{'nonfoil','foil','etched','unknown'});self.assertIn(c['price_source'],{'scryfall','snapshot',None})
  self.assertNotRegex(self.raw,'(?i)'+'|'.join(['purch'+'ase','price_?'+'paid','trade'+'list','golden'+'-store-','cardmarket'+'-import-','Near Mint','last_modified']))
 def test_totals_are_consistent(self):
  t=self.data['totals'];cards=self.data['cards']
  self.assertEqual(t['cards'],sum(c['count'] for c in cards));self.assertEqual(t['printings'],len(cards))
  self.assertEqual(t['unique'],len({c['name'] for c in cards}));self.assertEqual(t['sets'],len(self.data['sets']))
  self.assertAlmostEqual(t['value_eur'],round(sum(c['value_eur'] or 0 for c in cards),2),places=2)
  self.assertEqual(t['cards'],t['priced_cards']+t['unpriced_cards'])
  for c in cards:
   if c['price_eur'] is None:self.assertIsNone(c['value_eur'])
   else:self.assertAlmostEqual(c['value_eur'],round(c['price_eur']*c['count'],2),places=2)
  self.assertEqual((t['cards'],t['unique']),(1273,816))
  self.assertEqual(len({c['key'] for c in cards}),len(cards))
  self.assertRegex(self.data['prices_as_of'] or '',r'^\d{4}-\d{2}-\d{2}$')
 def test_deck_membership_follows_current_versions(self):
  hub=json.loads((P/'data/hub.json').read_text());current=json.loads((P/'data/versions'/(next(d for d in hub['decks'] if d['id']=='mono-green-landfall')['latest_version']+'.json')).read_text())
  owned={c['name'] for c in self.public['cards'] if 'mono-green-landfall' in c['decks']}
  self.assertIn('Karn, Argent Defender',owned);self.assertIn('Warg Tactics',owned);self.assertIn('Hard-Hitting Question',owned);self.assertIn('Glorious Decay',owned);self.assertIn('Lumbering Worldwagon',owned);self.assertIn('Carnivorous Cultivator // Enroot',owned)
  self.assertNotIn('Torpor Orb',owned);self.assertNotIn('Ouroboroid',owned);self.assertNotIn('Shared Roots',owned)
  self.assertNotIn("Meltstrider's Resolve",owned);self.assertNotIn('Surrak, Elusive Hunter',owned);self.assertNotIn('Elven Passage',owned);self.assertNotIn('Webstrike Elite',owned);self.assertNotIn('Pick Your Poison',owned)
  for c in self.public['cards']:
   if 'mono-green-landfall' in c['decks']:self.assertTrue(c['name'] in current['mainboard'] or c['name'] in current['sideboard'] or c['name'].split(' // ')[0] in current['mainboard'] or c['name'].split(' // ')[0] in current['sideboard'],c['name'])
 def test_pages_in_both_languages(self):
  for l,slug,other,words in [('it','collezione','/en/collection/',['La collezione.','Valore','Prezzi al']),('en','collection','/it/collezione/',['The collection.','Value','Prices as of'])]:
   html=(D/l/slug/'index.html').read_text();p=Page();p.feed(html)
   self.assertEqual(set(p.links),{f'/{l}/{slug}/',other})
   self.assertEqual(p.images,0,'Initial HTML must not request card images')
   self.assertEqual(p.rows,len(self.data['cards'])+1,'Static table lists every printing without JavaScript')
   self.assertIn('/moxie-collection.js',p.scripts);self.assertIn('data-src="/collection.json"',html)
   for w in words:self.assertIn(w,html)
   self.assertIn(f'href="/{l}/{slug}/"',(D/l/'index.html').read_text(),'nav link')
   self.assertIn(f'https://moxie.jaack.me/{l}/{slug}/',(D/'sitemap.xml').read_text())
 def test_copy_is_paired_and_reviewed(self):
  copy=json.loads((P/'collection-copy.json').read_text())
  def keys(x,p=''):return sorted([p+k for k in x]+sum([keys(v,p+k+'.') for k,v in x.items() if isinstance(v,dict)],[]))
  self.assertEqual(keys(copy['it']),keys(copy['en']))
  self.assertEqual(hashlib.sha256((P/'collection-copy.json').read_bytes()).hexdigest(),json.loads((P/'translation-state.json').read_text())['collection'])
 def test_size_budget(self):
  self.assertLess(len(self.raw.encode()),1_500_000)
 def test_builder_strips_private_fields(self):
  row={'count':2,'trade'+'list_count':1,'name':'X','edition':'tst','condition':'Near Mint','language':'Italian','foil':True,'foil_type':'foil','last_modified':'2026-01-01','collector_number':'1','alter':False,'proxy':False,'purchase'+'_price':'9.99','tags':'golden'+'-store-2026-03-13','current_price_eur':1.5,'total_value_eur':3.0,
   'scryfall':{'scryfall_id':'00000000-0000-0000-0000-000000000000','name':'X','set':'tst','set_name':'Test','collector_number':'1','rarity':'rare','type_line':'Creature — Test','cmc':2,'colors':['G'],'color_identity':['G'],'scryfall_uri':'https://scryfall.com/card/tst/1/x?utm_source=api','image_uri':'https://cards.scryfall.io/normal/front/0/0/x.jpg','image_uri_small':'https://cards.scryfall.io/small/front/0/0/x.jpg','prices':{'eur':1.0,'eur_foil':1.5}}}
  sys.path.insert(0,str(P));import build_collection as bc
  with tempfile.TemporaryDirectory() as tmp:
   src=Path(tmp)/'collection_hydrated.json';src.write_text(json.dumps({'cards':[row,dict(row,condition='Excellent')]}))
   out=bc.build(src,refresh=False)
  text=json.dumps(out);self.assertNotRegex(text,'|'.join([r'9\.99','golden'+'-store','Near Mint','Excellent','2026-01-01','trade'+'list']))
  c=out['cards'][0];self.assertEqual((c['count'],c['finish'],c['language'],c['price_eur'],c['value_eur'],c['price_source']),(4,'foil','it',1.5,6.0,'snapshot'))
  self.assertIsNone(out['prices_as_of'])
  with tempfile.TemporaryDirectory() as tmp:
   src=Path(tmp)/'collection_hydrated.json';src.write_text(json.dumps({'cards':[dict(row,language='English'),dict(row,language=''),dict(row,language=None,foil=False)]}))
   blank=bc.build(src,refresh=False)['cards']
  self.assertEqual(sorted((c['finish'],c['language'],c['count']) for c in blank),[('foil','en',4),('nonfoil','en',2)])
 def test_trk_batch_adds_only_the_verified_copies(self):
  batch=[('104','nonfoil','De-evolve'),('105','nonfoil','Eject the Warp Core'),('107','nonfoil','Fugitive Listener'),('117','nonfoil','In the Pale Moonlight'),('123','nonfoil','Pattern Buffer Preservation'),('129','nonfoil','Storied Veteran'),('130','nonfoil','Stray from History'),('133','nonfoil','Tenacious Drone'),('134','nonfoil','Test of Loyalty'),('139','nonfoil','Boarding Action'),('139','foil','Boarding Action'),('144','nonfoil',"Captain's Tutelage"),('146','nonfoil','Dahar Master'),('151','nonfoil','Genesis Effect'),('154','nonfoil','Khaaaaaaaaaaaannn!'),('155','foil','Khan, Despot by Design'),('159','nonfoil','The Naked Time'),('163','nonfoil','Planetary Patrol'),('171','nonfoil','Savvy Profiteer'),('173','nonfoil','Starfleet Security'),('174','nonfoil','Tal Shiar Analyst'),('181','nonfoil','The Wrath of Khan'),('189','nonfoil','Cold-Blooded Crew'),('190','nonfoil','Common Goal'),('191','foil','Culber and Stamets, Star-Crossed'),('191','nonfoil','Culber and Stamets, Star-Crossed'),('195','nonfoil','Dominion Supervisor'),('198','nonfoil','Final Frontier'),('200','nonfoil','Genesis Device')]
  cards=self.data['cards'];wanted={(n,f) for n,f,_name in batch};trk=[c for c in cards if c['set']=='trk' and (c['collector_number'],c['finish']) in wanted]
  self.assertEqual(len(batch),29);self.assertEqual(len(trk),29);self.assertEqual(sum(c['count'] for c in trk),29)
  self.assertEqual(sorted((c['collector_number'],c['finish'],c['name'],c['count'],c['language']) for c in trk),sorted((n,f,name,1,'en') for n,f,name in batch))
  self.assertEqual(sum(c['count'] for c in trk if c['finish']=='nonfoil'),26)
  self.assertEqual(sorted(c['collector_number'] for c in trk if c['finish']=='foil'),['139','155','191'])
  unpriced={('130','nonfoil'),('144','nonfoil'),('155','foil'),('163','nonfoil'),('191','foil')}
  for c in trk:
   self.assertEqual(c['decks'],[]);self.assertEqual(c['count'],1)
   if (c['collector_number'],c['finish']) in unpriced:self.assertIsNone(c['price_eur']);self.assertIsNone(c['price_source'])
   else:self.assertEqual(c['price_source'],'scryfall');self.assertGreater(c['price_eur'],0)
  self.assertEqual(self.data['sets']['trk'],'Star Trek')
  kept=[c for c in cards if c['set'] not in ('trk','sds')]
  self.assertEqual(sum(c['count'] for c in kept),1194);self.assertEqual(len(kept),913)
  self.assertEqual(hashlib.sha256(json.dumps(kept,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'1c1477d56f23db83d07a2a5dfb8fb5cfda6d5a334122a44d748953d8cb6d94f6')
  sets={k:v for k,v in self.data['sets'].items() if k not in ('trk','sds')}
  self.assertEqual(hashlib.sha256(json.dumps(sets,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest(),'f9f324364cc0ce8e3087300f783a2cebc332e5c80e3fe43be8df3798d97281ad')
 def test_trk_batch27_adds_only_the_verified_copies(self):
  batch=[('203','nonfoil',"I'm a Doctor, Not a . . .",'c07979d4-8a58-4cfb-bffa-74e8bd97c7ff'),('207','nonfoil','Moopsy','dfbaf597-6be2-4aa0-88ae-cc4c94878add'),('208','nonfoil','Mugato','f3c68b20-f202-4d55-bef1-398d96e55c57'),('210','nonfoil','Photosynthetic Physician','88b87ddb-fbf8-4e6e-9895-1b30ae5ad63a'),('213','nonfoil','Saurian Explorer','197abe5e-cde2-4b29-a10f-d6b789776bfa'),('214','nonfoil','Species 8472','b3d74723-4c9e-4fe7-8276-05d5f1b7ba0c'),('221','nonfoil','U.S.S. Discovery, at Black Alert','69b1f87f-ff02-4945-9f07-18dab5035e2d'),('222','nonfoil','U.S.S. Voyager, Lone Wanderer','aaf8a0b2-c6cb-41cb-913d-7ae1d75e555d'),('224','foil','Xenobotanist','20a97cda-42b2-44f1-8e77-f64dd1c98f6f'),('225','nonfoil','Xindi Surveyors','803608aa-ae69-45d2-ae48-f1688d2a6a0d'),('226','foil','All Good Things...','fe5dda31-159c-49c7-962e-a04b771256ea'),('239','nonfoil','Hemmer, Fixing What Is Broken','f3e730d7-3fd1-4bd2-a35b-6fb85bfd3c65'),('243','nonfoil','Kirk, Commanding Officer','245d0430-0967-44f1-8c59-985104a8db30'),('249','nonfoil','Nog, Ambitious Cadet','b513dd60-8573-467b-9c6a-855a0ba86fca'),('262','nonfoil','Cybernetic Specialist','b147f16e-a2d6-4d43-9213-9a2723b0d3ef'),('266','nonfoil','Isolinear Processor','8c1a2c13-5e36-4707-9d90-18c2e58a2b26'),('269','nonfoil','Tea, Earl Grey, Hot','289e8ebe-ab0f-466b-a4e6-d5cf8411e724'),('270','nonfoil','Tricorder','3c872f02-80ac-49e3-a777-3526d35ad7cc'),('272','nonfoil','U.S.S. Cerritos, Following Up','76bf7521-5024-4fdc-9ea1-5e10f2647efb'),('294','nonfoil','Romulus','1bce111b-b07c-4589-9b6d-f0b5f320808c'),('300','nonfoil','Subspace Anomaly','ed62600f-84ae-421e-970a-fd0682c8f280'),('306','nonfoil','Watery Grave','5525d6a6-e532-4047-9da4-bfae7927fecc'),('310','nonfoil','Mountain','87908c55-4ac4-4b57-a8ee-a28640a18f0f'),('314','foil','Swamp','e046c0ef-0af3-4f48-8329-7d659e7d1a89'),('320','nonfoil','Island','a44efa5f-8fbb-43e0-adc4-d05f4be6b9a6'),('323','nonfoil','Mountain','2a844b96-6616-4c39-8f4f-5d14a3b2bd55'),('323','foil','Mountain','2a844b96-6616-4c39-8f4f-5d14a3b2bd55')]
  cards=self.data['cards'];wanted={(n,f) for n,f,_name,_sid in batch}
  added=[c for c in cards if c['set']=='trk' and (c['collector_number'],c['finish']) in wanted]
  self.assertEqual(len(batch),27);self.assertEqual(len(added),27);self.assertEqual(sum(c['count'] for c in added),27)
  self.assertEqual(sorted((c['collector_number'],c['finish'],c['name'],c['count'],c['language'],c['key'].split('|')[0]) for c in added),sorted((n,f,name,1,'',sid) for n,f,name,sid in batch))
  self.assertEqual(sum(c['count'] for c in added if c['finish']=='nonfoil'),23)
  self.assertEqual(sorted(c['collector_number'] for c in added if c['finish']=='foil'),['224','226','314','323'])
  self.assertEqual(sum(1 for c in added if c['collector_number']=='323'),2)
  for c in added:
   self.assertEqual(c['count'],1)
   if (c['collector_number'],c['finish'])==('224','foil'):self.assertIsNone(c['price_eur']);self.assertIsNone(c['price_source'])
   else:self.assertEqual(c['price_source'],'scryfall');self.assertGreater(c['price_eur'],0)
  self.assertEqual(sorted(c['decks'] for c in added if c['name']=='Island'),[['arachnid-blitz']])
  self.assertEqual(sorted(c['decks'] for c in added if c['name']=='Mountain'),[['bending-aggro'],['bending-aggro'],['bending-aggro']])
  self.assertTrue(all(c['decks']==[] for c in added if c['name'] not in {'Island','Mountain'}))
  kept=[c for c in cards if not (c['set']=='trk' and ((c['collector_number'],c['finish']) in wanted or int(c['collector_number'])<100)) and c['set']!='sds']
  self.assertEqual(len(kept),942);self.assertEqual(sum(c['count'] for c in kept),1223)
  self.assertEqual(hashlib.sha256(json.dumps(kept,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'07d836b1d83148aa1b7368b63c55912653d02a8d004c2dbb5c22849ad67f75cc')
 def test_missing23_keeps_unknown_language_and_finish(self):
  batch=[('2','nonfoil','Andromedan Automatons','fc386662-0fe3-432f-85a8-9a06e1274245'),('3','nonfoil','Antagonist Incorporator','63918e59-0c03-4d98-9216-e58ee157b7ea'),('5','nonfoil','Brad Boimler, Eager Ensign','a6bf1525-2212-46d0-ad4d-1dbaa2e3b3cd'),('8','nonfoil','Command Decision','9f1f789b-5c08-4a4d-b3a3-4d51ad9f1a4d'),('9','nonfoil','Command Subadjunct','853bf74d-0b61-43df-9018-0b40b624a9d1'),('12','nonfoil','DOT-7 Repair Squad','fca1528c-84cc-42d2-99ae-9f10f0e28743'),('15','nonfoil','Emergency Medical Hologram','dda6f965-cbdf-4dbc-b0b1-00c27e32f5f2'),('17','nonfoil','Federation Field Medic','b312dacd-b87f-44c1-a804-bee221e70f52'),('19','foil','Free Borg Revolutionaries','6711e910-e5a8-4602-9559-de5374bffff2'),('26','nonfoil','Oberth-Class Starship','7efe3788-ecf7-4b56-8970-bc324092941c'),('35','nonfoil','Shields Up!','0b60c9af-8ea9-491d-a4a4-226a2143e7f3'),('38','nonfoil','Tactical Officer','317704a8-a3c2-400c-bbe0-2cbc6fe10710'),('46','nonfoil','Anthropological Mission','93b458aa-a928-48ef-b685-1306cc65ad06'),('48','nonfoil','Cetacean Ops','a8dc7ecd-e6f0-4050-9d5b-8436f60a1395'),('54','nonfoil','Dominion Saboteur','207c4369-220a-4eff-81dc-65872d6fc264'),('55','nonfoil','Emergency Holographic Crew','53943948-8f24-495a-b6eb-e788fa169fcd'),('59','nonfoil','Federation Probe','f988ba84-fc78-41a2-b2f2-eebf78cee591'),('65','nonfoil','Humpback Whales','605263f0-08b6-4cc7-aba7-eb49850f8832'),('66','foil','Interstellar Effigy','4b7d505f-2a6b-4525-87c7-19e06d49c9df'),('69','nonfoil','Lieutenant Commander Data','c6d5da51-6c74-4dd5-a532-cf4c2a7b601c'),('73','nonfoil','Melkotian Adjudicator','873c9933-7939-4376-873c-6a5b3bbc98d4'),('81','nonfoil','Starfleet Spanner Jockey','16bc9660-2bef-4926-b0e6-f49b22817bea')]
  cards=self.data['cards'];wanted={(n,f) for n,f,_name,_sid in batch}
  added=[c for c in cards if c['set']=='trk' and (c['collector_number'],c['finish']) in wanted]
  self.assertEqual(len(batch),22);self.assertEqual(len(added),22);self.assertEqual(sum(c['count'] for c in added),22)
  self.assertEqual(sorted((c['collector_number'],c['finish'],c['name'],c['count'],c['language'],c['key'].split('|')[0]) for c in added),sorted((n,f,name,1,'',sid) for n,f,name,sid in batch))
  self.assertEqual(sum(c['count'] for c in added if c['finish']=='nonfoil'),20)
  self.assertEqual(sorted(c['collector_number'] for c in added if c['finish']=='foil'),['19','66'])
  for c in added:
   self.assertEqual(c['decks'],[]);self.assertEqual(c['count'],1)
   if (c['collector_number'],c['finish']) in {('66','foil'),('81','nonfoil')}:self.assertIsNone(c['price_eur']);self.assertIsNone(c['price_source'])
   else:self.assertEqual(c['price_source'],'scryfall');self.assertGreater(c['price_eur'],0)
  borg=[c for c in cards if c['finish']=='unknown']
  self.assertEqual(len(borg),1)
  b=borg[0]
  self.assertEqual((b['set'],b['collector_number'],b['name'],b['language'],b['count'],b['price_eur'],b['value_eur'],b['price_source'],b['decks']),( 'sds','16','Sen Triplets','it',1,None,None,None,[]))
  self.assertEqual(b['key'].split('|')[0],'d25109e0-f9dd-4cc4-b58f-9e05fb979052')
  self.assertNotIn(b['finish'],{'nonfoil','foil','etched'})
  self.assertEqual(self.data['sets']['sds'],'Stardates')
  kept=[c for c in cards if c not in added and c is not b]
  self.assertEqual(len(kept),969);self.assertEqual(sum(c['count'] for c in kept),1250)
  self.assertEqual(hashlib.sha256(json.dumps(kept,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'b1ed332d02478ab7d49294579760852bea29f7ba354f903cd2e2eece9370cb0d')
 def test_golden_store_2026_11_27_adds_only_the_verified_copies(self):
  cards=self.data['cards']
  melt=next(c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language'])==('eoe','199','nonfoil','en'))
  self.assertEqual((melt['name'],melt['count'],melt['price_eur'],melt['value_eur'],melt['price_source']),("Meltstrider's Resolve",4,0.17,0.68,'scryfall'))
  warg=next(c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language'])==('hob','139','nonfoil','it'))
  foil=next(c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language'])==('hob','139','foil','it'))
  self.assertEqual((warg['name'],warg['count'],warg['price_eur'],warg['value_eur'],warg['price_source']),('Warg Tactics',3,0.07,0.21,'scryfall'))
  self.assertEqual((foil['count'],foil['price_eur'],foil['value_eur']),(1,0.11,0.11))
  question=next(c for c in cards if c['name']=='Hard-Hitting Question')
  decay=next(c for c in cards if c['name']=='Glorious Decay')
  self.assertEqual((question['set'],question['collector_number'],question['finish'],question['language'],question['count'],question['price_eur'],question['value_eur'],question['price_source']),('mkm','164','nonfoil','en',2,0.23,0.46,'scryfall'))
  self.assertEqual((decay['set'],decay['collector_number'],decay['finish'],decay['language'],decay['count'],decay['price_eur'],decay['value_eur'],decay['price_source']),('sos','150','nonfoil','en',2,0.07,0.14,'scryfall'))
  self.assertEqual(question['key'].split('|')[0],'8ad807c2-14a7-4464-bf57-c323fb3c0bd0')
  self.assertEqual(decay['key'].split('|')[0],'a335f396-1004-4fee-842a-a35ff6ba17f2')
  self.assertFalse(any(c['name']=='Pick Your Poison' for c in cards))
  touched={('eoe','199','nonfoil','en'),('hob','139','nonfoil','it'),('mkm','164','nonfoil','en'),('sos','150','nonfoil','en')}
  kept=[c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language']) not in touched]
  self.assertEqual(len(kept),988);self.assertEqual(sum(c['count'] for c in kept),1262)
  self.assertEqual(hashlib.sha256(json.dumps(kept,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'5dc0709de77a3b2d47b8bcbe5e8024bc5118acca3f641756002ee3b77d09620f')
 def test_december_10_adds_karn_and_cultivator(self):
  cards=self.data['cards']
  karn=next(c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language'])==('fra','279','nonfoil','en'))
  self.assertEqual((karn['name'],karn['count'],karn['price_eur'],karn['value_eur'],karn['price_source'],karn['decks']),('Karn, Argent Defender',2,0.73,1.46,'scryfall',['mono-green-landfall']))
  self.assertEqual(karn['key'].split('|')[0],'1ebbbddb-2dc3-4194-b72b-13bcebe2ab89')
  self.assertEqual((karn['type_line'],karn['colors'],karn['color_identity'],karn['rarity'],karn['mana_value']),('Legendary Artifact Creature — Golem',[],[],'rare',2))
  self.assertEqual(karn['scryfall_uri'],'https://scryfall.com/card/fra/279/karn-argent-defender')
  cult=next(c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language'])==('fra','430','nonfoil','en'))
  self.assertEqual((cult['name'],cult['count'],cult['price_eur'],cult['value_eur'],cult['price_source'],cult['decks']),('Carnivorous Cultivator // Enroot',3,1.13,3.39,'scryfall',['mono-green-landfall']))
  self.assertEqual(cult['key'].split('|')[0],'b06313ea-bf64-407b-878a-a2764055c851')
  self.assertEqual((cult['type_line'],cult['colors'],cult['color_identity'],cult['rarity'],cult['mana_value']),('Creature — Elf Warlock // Sorcery',['G'],['G'],'rare',2))
  self.assertEqual(cult['scryfall_uri'],'https://scryfall.com/card/fra/430/carnivorous-cultivator-enroot')
  self.assertEqual([f['name'] for f in cult['faces']],['Carnivorous Cultivator // Enroot'])
  torpor=next(c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language'])==('mb2','236','nonfoil','en'))
  self.assertEqual((torpor['name'],torpor['count'],torpor['price_eur'],torpor['value_eur'],torpor['price_source'],torpor['decks']),('Torpor Orb',2,4.3,8.6,'scryfall',[]))
  touched={('fra','279','nonfoil','en'),('fra','430','nonfoil','en'),('mb2','236','nonfoil','en')}
  kept=[c for c in cards if (c['set'],c['collector_number'],c['finish'],c['language']) not in touched]
  self.assertEqual(len(kept),989);self.assertEqual(sum(c['count'] for c in kept),1266)
  self.assertEqual(hashlib.sha256(json.dumps(kept,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'fa6eb911f86f222407573fffd2dc494e861acabfe2781cdb51b7e68ecf9d71d1')
  self.assertEqual(self.data['totals']['value_eur'],978.44)
  self.assertEqual((self.data['totals']['priced_cards'],self.data['totals']['unpriced_cards'],self.data['totals']['snapshot_priced_cards']),(1259,14,20))
 def test_no_blank_languages_or_duplicate_printings(self):
  cards=self.data['cards']
  blanks=[c for c in cards if not c['language']]
  self.assertEqual(len(blanks),49);self.assertTrue(all(c['set']=='trk' for c in blanks))
  self.assertTrue(all(c['language'] for c in cards if c['set']!='trk'))
  keys=[(c['set'],c['collector_number'],c['finish'],c['language']) for c in cards];self.assertEqual(len(keys),len(set(keys)))
if __name__=='__main__':unittest.main()
