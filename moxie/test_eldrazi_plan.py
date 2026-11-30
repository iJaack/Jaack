"""Post-ban Eldrazi Tron plan: public numbers, owned counts and locale parity."""
import hashlib,json,re,unittest
from decimal import Decimal
from pathlib import Path
from html.parser import HTMLParser

P=Path(__file__).resolve().parent;D=P/'dist'
def eur(value):return Decimal(str(value))
BANNED={'Basking Broodscale','Malevolent Rumble','Blade of the Bloodchief'}

class Rows(HTMLParser):
 def __init__(self):
  super().__init__();self.rows=[];self.row=None;self.cell=None;self.ids=[];self.current=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if tag=='a' and a.get('aria-current')=='step':self.current=a['href']
  if tag=='tr':self.row=[]
  if tag in ['td','th']:self.cell=''
 def handle_data(self,text):
  if self.cell is not None:self.cell+=text
 def handle_endtag(self,tag):
  if tag in ['td','th'] and self.cell is not None:self.row.append(self.cell.strip());self.cell=None
  if tag=='tr' and self.row is not None:self.rows.append(self.row);self.row=None

class EldraziPlanTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.plan=json.loads((P/'data/eldrazi-tron-plan.json').read_text())
  cls.progress=json.loads((P/'data/eldrazi-tron-progress.json').read_text())
  cls.copy=json.loads((P/'eldrazi-tron-copy.json').read_text())
 def test_target_is_a_legal_provisional_75(self):
  main,side=self.plan['boards']['mainboard'],self.plan['boards']['sideboard']
  self.assertEqual(sum(x['qty'] for x in main),60);self.assertEqual(sum(x['qty'] for x in side),15)
  copies={}
  for board in (main,side):
   self.assertEqual(len({x['card'] for x in board}),len(board))
   for x in board:
    copies[x['card']]=copies.get(x['card'],0)+x['qty']
    if x.get('owned') is None:self.assertEqual(x['missing'],0);self.assertEqual(x['card'],'Forest')
    else:self.assertEqual(x['missing'],max(x['qty']-x['owned'],0))
    self.assertEqual(eur(x['missing'])*eur(x['unitEur']),eur(x['estimateEur']))
  self.assertTrue(all(q<=4 or n=='Forest' for n,q in copies.items()))
  self.assertFalse(set(copies)&BANNED)
  self.assertEqual((copies["Kozilek's Command"],copies['Chalice of the Void'],copies['Trinisphere'],copies['Torpor Orb']),(4,2,3,1))
 def test_prices_and_months_reconcile_without_private_sources(self):
  main=sum((eur(x['estimateEur']) for x in self.plan['boards']['mainboard']),eur(0))
  side=sum((eur(x['estimateEur']) for x in self.plan['boards']['sideboard']),eur(0))
  self.assertEqual((main,side,main+side),(eur('342.87'),eur('63.54'),eur('406.41')))
  self.assertEqual(eur(self.plan['missingEstimateEur']),main+side)
  self.assertEqual((eur(self.plan['uginPlaysetEur']),eur(self.plan['trinisphereCopiesEur'])),(eur('136.36'),eur('64.20')))
  bought=eur(0)
  for stage in self.plan['stages']:
   spend=eur(0)
   for x in stage['purchases']:
    self.assertEqual(eur(x['qty'])*eur(x['unitEur']),eur(x['subtotalEur']));spend+=eur(x['subtotalEur'])
    self.assertNotIn(x['card'],BANNED)
   self.assertEqual(spend,eur(stage['spendEur']));bought+=spend
  self.assertEqual(bought,eur('406.41'))
  first=self.plan['stages'][0]
  self.assertEqual((eur(first['budgetEur']),eur(first['carryoverInEur']),eur(first['spendEur']),eur(first['carryoverOutEur'])),(eur(40),eur(0),eur('39.20'),eur('0.80')))
  self.assertEqual(self.plan['stages'][1]['spendEur'],38.92)
  blob=json.dumps(self.plan)+json.dumps(self.copy)
  self.assertNotRegex(blob,r'/Users/|collection\.csv|Mac mini|/workspace/')
  self.assertNotIn('golden'+'-store-',blob)
 def test_progress_stays_at_zero_and_copy_is_paired(self):
  self.assertEqual(self.progress,{'startMonth':'2026-12','currentMonth':1,'completedMonths':0,'actualSpendEur':0,'purchasedCards':0})
  self.assertEqual(set(self.copy['it']),set(self.copy['en']))
  self.assertEqual(hashlib.sha256((P/'eldrazi-tron-copy.json').read_bytes()).hexdigest(),json.loads((P/'translation-state.json').read_text())['eldrazi-tron'])
  self.assertEqual(self.plan['approvedOn'],'2026-11-30');self.assertEqual(self.plan['supersedes'],'broodscale')
 def test_pages_render_the_plan_and_keep_languages_apart(self):
  ids=['direction','changed','list','timeline','sources','progress','month-1','month-2','months-3-4','months-5-6','months-7-10','month-11']
  for l,money_month,zero in [('it','€ 39,20','€ 0,00'),('en','€39.20','€0.00')]:
   text=(D/l/'modern/eldrazi-tron/index.html').read_text();page=Rows();page.feed(text)
   self.assertEqual(page.current,'#month-1')
   for key in ids:self.assertIn(key,page.ids)
   self.assertIn(f'href="/{l}/modern/broodscale/"',text)
   self.assertIn('https://magic.wizards.com/en/news/announcements/banned-and-restricted-november-30-2026',text)
   self.assertIn('https://www.mtgo.com/decklist/modern-challenge-32-2026-11-3012859888',text)
   for phrase in ['leandru','Cedric Phillips','Basking Broodscale','Malevolent Rumble','Blade of the Bloodchief','Kozilek','Sowing Mycospawn','Ugin, Eye of the Storms',money_month]:
    self.assertIn(phrase,text)
   self.assertIn(self.copy[l]['progress_label'],text)
   self.assertIn(('Spesa effettiva: ' if l=='it' else 'Actual spend: ')+zero,text)
   self.assertIn('0 '+self.copy[l]['bought'],text)
   self.assertLess(len(text.encode()),150_000)
   shown=[row for row in page.rows if len(row)==5 and row[0].isdigit()]
   target=[x for board in self.plan['boards'].values() for x in board]
   self.assertEqual(len(shown),len(target))
   for row,card in zip(shown,target):
    self.assertTrue(row[1].startswith(card['card']),row[1]);self.assertEqual(row[0],str(card['qty']));self.assertEqual(row[3],str(card['missing']))
  en=(D/'en/modern/eldrazi-tron/index.html').read_text()
  self.assertNotRegex(en,r'Mese \d|Possedute|Mancano|già|Piano archiviato|Riporto|mercoledì|circa|Qtà')
  it=(D/'it/modern/eldrazi-tron/index.html').read_text()
  self.assertNotRegex(it,r'Owned|Missing|Estimated spend|Archived plan|Planned purchases')

if __name__=='__main__':unittest.main()
