import json,glob,os,cv2
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
R='/home/claude/spsplast/'; d=json.load(open(R+'data/models-2027.json')); M=d['models'] if isinstance(d,dict) else d; by={m['slug']:m for m in M}
def one(f):
    b=os.path.basename(f)[:-4]; ren=b.endswith('-3d') and b not in by; s=b[:-3] if ren else b
    n=f"/catalog/2027/{by[s]['section']}-{s}-studio{'-3d' if ren else ''}.webp"; Image.open(f).convert('RGB').save(R+'public'+n,quality=90,method=6); return s,n,os.path.getsize(R+'public'+n)
if __name__=='__main__':
    fs=sorted(glob.glob('o/*.png')); r=list(ProcessPoolExecutor(2).map(one,fs)); print(len(r),sum(x[2] for x in r)//1024,'KB max',max(r,key=lambda x:x[2]))
    ref={}
    for s,n,_ in r:
        im=by[s]['images']; ref[s]={'scene':im['scene'],'sceneSm':im['sceneSm'],'molds':{'A':n},'tiles':im['tiles']}
    json.dump({'comment':"2026-12-26 (egasi: «PDF katalogimizda bunaqa emas-ku»): saytdagi qolip rasmi = bosma katalogdagi qolip rasmi — o'sha surat, o'sha rakurs, o'sha studiya foni (oq/krem qolip to'q fonda, qora qolip och fonda). Skript: scripts/extract/qolip_studiya_2026_12_26.py",'applyStatic':True,'force':True,'add':[],'refresh':ref},open(R+'scripts/catalog-add-2026-12-26-z-studiya.json','w'),ensure_ascii=False,indent=1)
    print('studiyasiz:',[(m['section'],m['slug']) for m in M if m['section'] in('fasad','termopanel','fasad_dekor','zabor','skameyka') and m['slug'] not in ref])
