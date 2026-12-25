import json,sys,os,urllib.request as u
H={'User-Agent':'Mozilla/5.0'}
def g(x): return u.urlopen(u.Request(x,headers=H),timeout=90).read()
for m in sys.argv[1:]:
    f=json.loads(g(f'https://api.polyhaven.com/files/{m}'))['gltf']['2k']['gltf']; d=f'as/{m}'; os.makedirs(d,exist_ok=True); open(f'{d}/{m}.gltf','wb').write(g(f['url']))
    for p,i in f['include'].items(): os.makedirs(os.path.dirname(f'{d}/{p}'),exist_ok=True); open(f'{d}/{p}','wb').write(g(i['url']))
    print(m,os.popen(f'du -sh {d}').read())
