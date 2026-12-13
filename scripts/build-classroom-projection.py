#!/usr/bin/env python3
"""Build the no-input, offline classroom projection from the published page model."""
from pathlib import Path
from base64 import b64encode
import json
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'data/evidence-to-action-studio.json').read_text())
by={p['code']:p for p in d['pages']};slides=[]
def add(n,kind,title,body,notes=''):
 slides.append(dict(session=n,sessionTitle=['Frame the problem','Check the advice','Write your recommendation','Try the library case'][n-1],kind=kind,title=title,body=body,notes=notes))
def fields(p):
 return '\n\n'.join(b['label']+'\n'+b['prompt'] for b in p['blocks'] if b['type']=='field')
def source(n,code):
 for b in by[code]['blocks']:
  if b['type'] == 'source':
   kind = 'Prepared AI example' if 'Authored simulation' in b['source'] else 'Source record'
   add(n, code+' / '+kind, b['label'], b['source']+'\n\n'+b['text'])
def notes(n):
 return next(b['text'] for b in by['T'+str(n+4).zfill(2)]['blocks'] if b['type']=='note')
for n in range(1,5):
 add(n, 'Begin', [
  'Should AI water our school garden?',
  'Which claims can we check?',
  'What would change your advice?',
  'Should the library use a reading display?'
 ][n-1], [
  'Choose a first option on S02 before you see the garden records. What matters most to you?',
  'Keep your first request nearby. Find one useful idea in the replies and one claim you need to check.',
  'Listen to the people involved. Change your request before you read the revised reply.',
  'Read the new records and work independently on S13. Keep your first response before discussing it.'
 ][n-1])
 if n==1:
  add(n,'The assignment',by['S01']['title'].replace('\n',' '),by['S01']['blocks'][0]['text'])
  add(n,'First thoughts',by['S02']['title'].replace('\n',' '),fields(by['S02']))
  source(n,'S03')
  add(n,'Ask for help',by['S04']['title'].replace('\n',' '),fields(by['S04'])+'\n\nKeep your request. The reply on the next page was written before class.')
 elif n==2:
  source(n,'S05')
  add(n,'Read the reply',by['S06']['title'].replace('\n',' '),fields(by['S06']))
  add(n,'Independent check',by['S07']['title'].replace('\n',' '),fields(by['S07']),notes(n))
 elif n==3:
  source(n,'S08')
  add(n,'Ask again',by['S09']['title'].replace('\n',' '),fields(by['S09'])+'\n\nWrite your revised brief before the next slide.')
  add(n,'Prepared AI revision',by['S10']['title'].replace('\n',' '),by['S10']['blocks'][0]['text']+'\n\nThis example was written before class. Check it against the original log.')
  add(n,'Evaluate the change','What improved? What remains yours?',fields(by['S10']))
  add(n,'Write to the school',by['S11']['title'].replace('\n',' '),fields(by['S11']),notes(n))
 else:
  source(n,'S12')
  add(n,'Independent first response',by['S13']['title'].replace('\n',' '),fields(by['S13'])+'\n\nPreserve the first response before discussion. The next slide is for after feedback.')
  add(n,'After discussion',by['S14']['title'].replace('\n',' '),fields(by['S14']),notes(n))
template=(ROOT/'scripts/pdf_assets/classroom-projection.html.in').read_text()
# Inline the site mark so saved classroom slides remain self-contained.
mark = b64encode((ROOT/'assets/vizancia-mark.svg').read_bytes()).decode('ascii')
assert template.count('__SLIDES__') == template.count('__MARK__') == 1
template = template.replace('__MARK__', mark)
(ROOT/'teachers/activity/index.html').write_text(template.replace('__SLIDES__',json.dumps(slides,ensure_ascii=False).replace('</','<\\/')))
print('Built',len(slides),'slides across four sessions; no input, storage or live requests.')
