import json, pathlib, urllib.request, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'GameRadarPrototype/0.1'})
    with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
def main():
    path=ROOT/'data/catalog.json'; old=json.loads(path.read_text()); games={g['id']:g for g in old['games']}; curation=json.loads((ROOT/'data/curation.json').read_text()); data=fetch('https://store.steampowered.com/api/featuredcategories?cc=us&l=english'); count=0
    for key,status in [('coming_soon','Upcoming'),('new_releases','Released')]:
        for item in data.get(key,{}).get('items',[]):
            if item.get('type',0)!=0:continue
            id=str(int(item['id'])); games[id]={'id':id,'name':item['name'],'status':status,'date':None,'image':item.get('large_capsule_image') or item.get('header_image') or '', 'url':f'https://store.steampowered.com/app/{id}/','source':'Steam featured categories'};count+=1
    if not count:raise RuntimeError('No results; preserving previous catalog')
    hidden=set(map(str,curation['hidden']));featured=set(map(str,curation['featured'])); result=sorted((g for g in games.values() if g['id'] not in hidden),key=lambda g:(g['id'] not in featured,g['status']!='Upcoming',g['name'].lower()))
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps({'games':result},ensure_ascii=False,indent=2)+'\n');tmp.replace(path)
if __name__=='__main__':main()
