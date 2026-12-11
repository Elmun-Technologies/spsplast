# Sayt uchun qolip kesmalari: egasining suratlaridan (fonsiz), kvadrat 1200 px WebP (pad 7%), cutout_2027 bilan bir xil ko'rinish
import os, numpy as np
from PIL import Image
OUT='/home/claude/wt-fasad/public/catalog/2027'
def square(rgba, size=1200, pad=0.07):
    rgba=rgba.crop(rgba.getbbox()); inner=round(size*(1-2*pad))
    s=min(inner/rgba.width, inner/rgba.height)
    r=rgba.resize((max(1,round(rgba.width*s)),max(1,round(rgba.height*s))),Image.LANCZOS)
    c=Image.new('RGBA',(size,size),(0,0,0,0)); c.alpha_composite(r,((size-r.width)//2,(size-r.height)//2)); return c
def save(rgba,name):
    square(rgba).save(os.path.join(OUT,name),'WEBP',quality=82,method=6,alpha_quality=90,exact=False); return name
def cut(path,rot=0):
    c=Image.open(path).convert('RGBA'); c=c.crop(c.getbbox())
    if rot: c=c.rotate(rot,expand=True,resample=Image.BICUBIC); c=c.crop(c.getbbox())
    return c
def pair(pp,ab,horizontal=True,gap=0.06):
    # ikkala qolip bir kadrda: tepada qora PP, pastda oq ABS (yotiq) yoki yonma-yon (kvadrat)
    w=max(pp.width,ab.width); 
    if horizontal:
        g=round(max(pp.height,ab.height)*gap*2.2); H=pp.height+ab.height+g
        c=Image.new('RGBA',(w,H),(0,0,0,0)); c.alpha_composite(pp,((w-pp.width)//2,0)); c.alpha_composite(ab,((w-ab.width)//2,pp.height+g))
    else:
        g=round(w*gap); h=max(pp.height,ab.height)
        c=Image.new('RGBA',(pp.width+ab.width+g,h),(0,0,0,0)); c.alpha_composite(pp,(0,(h-pp.height)//2)); c.alpha_composite(ab,(pp.width+g,(h-ab.height)//2))
    return c
SLUG={1:'fsd-001-120x40-dekor-1',2:'fsd-002-120x40-dekor-2',3:'fsd-003-120x40-dekor-3',4:'fsd-004-120x40-dekor-4',5:'fsd-005-120x40-dekor-5',6:'fsd-006-120x40-dekor-6',7:'fsd-007-120x40-dekor-7',8:'fsd-008-120x40-dekor-8',9:'fsd-009-100x50-dekor-1',10:'fsd-010-100x50-dekor-2',11:'fsd-011-100x50-dekor-3',12:'fsd-012-80x40-dekor-1',13:'fsd-013-80x40-dekor-2',14:'fsd-014-80x40-dekor-3',15:'fsd-015-50x50-dekor-1',16:'fsd-016-50x50-dekor-2'}
done={}
for n,slug in SLUG.items():
    rot=0 if n in (15,16) else -90
    pp=cut(f'cut2/FSD-{n:03d}-pp.png',rot); ab=cut(f'cut2/FSD-{n:03d}-abs.png',rot)
    done[slug]=save(pair(pp,ab,horizontal=n not in (15,16)),f'fasad_dekor-{slug}-qolip.webp')
SINGLE={'krn-005-35x120-karniz':'cut2/KRN-005.png','krn-006-50x120-karniz':'cut2/KRN-006.png','krn-007-35x120-karniz':'cut2/KRN-007.png','krn-008-30x120-karniz':'cut2/KRN-008.png','krn-010-20x120-karniz':'cut2/KRN-010.png',
 'nl-003-15x120-tyaga':'cut3/u13.png','pl-002-40x120-pilyastra':'cut3/u16.png','pl-004-40x120-riflyoniy':'cut3/u17.png','pl-014-40x120-pilyastra':'cut3/u19.png',
 'sl-002-75x40-sokol':'cut3/u23.png','sl-004-80x60-sokol':'cut3/u21.png'}
for slug,p in SINGLE.items(): done[slug]=save(cut(p),f'fasad_dekor-{slug}-qolip.webp')
import json; json.dump(done,open('site_done.json','w'),indent=1); print(len(done))
# 2026-12-09 (egasining 2-tekshiruvi yakuni): compose.py SINGLE bilan bir xil manba; hammasi sutrang
K2026={'krn-005-35x120-karniz':'cut5/K02.png','krn-007-35x120-karniz':'cut5/K03.png','krn-010-20x120-karniz':'cut5/K27.png','nl-001-15x120-tyaga':'cut4/P06m.png','nl-003-15x120-tyaga':'cut5/P07m.png',
 'pl-002-40x120-pilyastra':'cut5/K18m.png','pl-004-40x120-riflyoniy':'cut5/P29m.png','pl-006-10x120-pilyastra':'cut5/K36m.png','pl-008-30x120-pilyastra':'cut5/K14m.png',
 'pl-014-40x120-pilyastra':'cut5/u19m.png','pl-016-30x120-pilyastra':'cut5/i3919c.png',
 'kpl-001-15-kapitel-baza':'cut5/K05.png','kpl-002-20-kapitel-baza':'cut5/K09.png','kpl-004-30-kapitel-baza':'cut5/K12_350.png','kpl-005-40-kapitel-baza':'cut5/K12_450.png',
 'kpl-007-15-kapitel-baza':'cut5/KPL007.png','kpl-006-50-kapitel-baza':'cut5/K12.png'}
if __name__=='__main__':
    for slug,p in K2026.items():
        assert os.path.exists(os.path.join(OUT,f'fasad_dekor-{slug}-qolip.webp')),slug
        save(cut(p),f'fasad_dekor-{slug}-qolip.webp'); print(slug)
