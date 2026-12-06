# Sokol / soty / yangi modellar: sayt fayllari (2026-12-06, egasining suratlari + AI muhitli sahnalar)
import os, json, hashlib, shutil, numpy as np
from PIL import Image
R='/home/claude/wt-fasad'; OUT=R+'/public/catalog/2027'; LIVE=R+'/media-src/live'; CLEAN=R+'/media-src/clean'
exec(open('site_imgs.py').read().split("SLUG={")[0])   # square/save/cut
def jpg(src,dst,q=95): Image.open(src).convert('RGB').save(dst,'JPEG',quality=q,subsampling=0,optimize=True)
def webp_photo(src,dst,w,q):
    im=Image.open(src).convert('RGB')
    if im.width>w: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    im.save(dst,'WEBP',quality=q,method=6)
SC={'sl-001':'ai/sl001_a.png','sl-002':'ai/sl002_b.png','sl-003':'ai/sl003_b.png','sl-004':'ai/sl004_a.png'}
TAY={'sl-001':'sl-001-75x50-sokol','sl-002':'sl-002-75x40-sokol','sl-003':'sl-003-60x40-sokol','sl-004':'sl-004-80x60-sokol'}
for k,src in SC.items():
    jpg(src,f'{R}/public/3d/{k}/r_04.jpg')
    webp_photo(src,f'{OUT}/tayyor-{TAY[k]}-tayyor-fasad.webp',1600,84)
# yangi qoliplar (statik)
save(cut('cut3/u25.png'),'fasad_dekor-sl-001-75x50-sokol-qolip.webp')
save(cut('cut3/u15.png'),'fasad_dekor-sl-003-60x40-sokol-qolip.webp')
save(cut('cut3/u24.png'),'fasad_dekor-sl-004-80x60-sokol-qolip.webp')
save(cut('cut3/u14.png'),'fasad_dekor-gul-naqshli-dekor-qolip.webp')
for k in ('sl-001','sl-003'):
    webp_photo(SC[k],f'{OUT}/fasad_dekor-{TAY[k]}-scene-3d.webp',2600,92)
    webp_photo(SC[k],f'{OUT}/fasad_dekor-{TAY[k]}-scene-sm-3d.webp',720,82)
# tirik (pipeline): sokol 650x300, soty qopqoqlari
man=json.load(open(CLEAN+'/manifest.json'))
def live(src_png, cut_png, live_name, key, note):
    dst=f'{LIVE}/{live_name}'; jpg(src_png,dst)
    a=np.asarray(Image.open(cut_png).convert('RGBA'))[...,3]; Image.fromarray(a).save(f'{CLEAN}/{key}.png',optimize=True)
    sha=hashlib.sha1(open(dst,'rb').read()).hexdigest()[:16]
    man[key]={'src':f'media-src/live/{live_name}','status':'ok','method':'kompozitsiya alfa','cover':0.0,'edge':0.0,'note':note,'sha':sha}
N="2026-12-06: egasining qolip surati; alfa = fon rangi bo'yicha kesma (R−G kalit / qavariq qobiq); images:bg qayta yasamasin"
live('up2/22.png','cut3/u22.png','sokol-qolip.jpg','fasad_dekor-sokol-mold-a',N)
live('up2/11.png','cut3/u11k.png','soty-ustun-qopqogi-qolip.jpg','zabor-soty-ustun-qopqogi-mold-a',N)
live('up2/12.png','cut3/u12k.png','soty-ikki-qiyali-qopqoq-qolip.jpg','zabor-soty-ikki-qiyali-qopqoq-mold-a',N)
jpg('ai/s650_a.png',f'{LIVE}/sokol-sahna.jpg')
json.dump(man,open(CLEAN+'/manifest.json','w'),ensure_ascii=False,indent=1); print('ok')
