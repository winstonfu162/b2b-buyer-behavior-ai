import json,urllib.request,urllib.parse,time,csv,re,os
queries=['"B2B" "generative AI" "buyer experience"','"organizational buying" "first-time" "information search"','"B2B" "Gen Z" "purchase" AI','"B2B" "first-time buyers" "generative AI"']
def abs_text(a):
 d=a.get('abstract_inverted_index') or {}
 return ' '.join(w for _,w in sorted((i,w) for w,ns in d.items() for i in ns))
for i,q in enumerate(queries,1):
 for db in ['Crossref','OpenAlex']:
  path=f'{db}{i}.json'
  if os.path.exists(path):continue
  param=urllib.parse.quote(q)
  url=('https://api.crossref.org/works?filter=from-pub-date:2017-01-01,until-pub-date:2026-12-24&rows=10&sort=relevance&select=title,DOI,abstract&query.bibliographic=' if db=='Crossref' else 'https://api.openalex.org/works?per_page=10&filter=from_publication_date:2017-01-01,to_publication_date:2026-12-24&select=id,title,doi,abstract_inverted_index&search=')+param
  try:
   x=json.load(urllib.request.urlopen(url,timeout=18))
   if db=='Crossref':r=[[(a.get('title')or[''])[0],a.get('DOI',''),re.sub('<[^>]*>','',a.get('abstract',''))] for a in x['message']['items']]
   else:r=[[a['title'],a.get('doi')or a['id'],abs_text(a)] for a in x['results']]
   json.dump(r,open(path,'w'));print(path,len(r),flush=True)
  except Exception as e:print(path,e,flush=True)
  time.sleep(4)
