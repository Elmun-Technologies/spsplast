# Skameyka qoliplari: media-src/live/<slug>-qolip.jpg (oq fon) + niqob media-src/clean/skameyka-<slug>-mold-a.png
# ("kompozitsiya alfa": rembg kesmasi tozalangan, sha bilan) + -sahna.jpg (asl DSC surat, 0.707 kesim)
import cv2, json, hashlib, os, shutil
os.chdir('/home/claude/spsplast'); D = '/home/claude/agent/skw'
L = [('usimlik', 's04-skameyka-oyogi-4', 98), ('panjara', 's07-skameyka-oyogi-7', None),
     ('royal', 'skameyka-royal', 110), ('komfort', 'skameyka-komfort', 113), ('modern', 'skameyka-modern', 92)]
man = json.load(open('media-src/clean/manifest.json'))
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()[:16]
for n, slug, dsc in L:
    src = f'media-src/live/{slug}-qolip.jpg'; shutil.copy(f'{D}/live/{n}-qolip.jpg', src)
    dst = f'skameyka-{slug}-mold-a'
    cv2.imwrite(f'media-src/clean/{dst}.png', cv2.imread(f'{D}/live/{n}-mask.png', 0))
    man[dst] = {"src": src, "status": "ok", "method": "kompozitsiya alfa", "cover": 0.0, "edge": 0.0,
                "note": f"2026-12-02: zavoddagi asl DSC surat (6000 px, DSC00{ {'usimlik':152,'panjara':143,'royal':141,'komfort':142,'modern':144}[n] }), rembg isnet + qo'lda tozalash (yog'och/devor bo'laklari), rang neytral; images:bg qayta yasamasin",
                "sha": sha(src)}
    if dsc:
        im = cv2.imread(f'{D}/sc/{n}.jpg'); cv2.imwrite(f'media-src/live/{slug}-sahna.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump(man, open('media-src/clean/manifest.json', 'w'), ensure_ascii=False, indent=1)
print('ok')
