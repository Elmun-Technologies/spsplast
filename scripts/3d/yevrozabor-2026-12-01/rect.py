import cv2, numpy as np, json, sys
S=4  # 1500 -> 6000
P={
 'milli_orta_qora':(128,[(152,52),(1228,45),(1232,338),(152,342)]),
 'kirpich_rect_qora':(128,[(160,655),(1230,650),(1238,948),(162,952)]),
 'milli_arka_qora':(129,[(170,32),(1265,30),(1265,335),(168,338)]),
 'kirpich_rect2_qora':(129,[(185,345),(1255,345),(1258,636),(188,640)]),
 # kamen: bu burchaklar XATO (yuqori qo'shni qolip gardishi). 2026-12-08 dan r1c/kamen = rect_kamen.py (ichki tosh maydoni bo'yicha)
 'kamen_mozaika_oq':(131,[(140,50),(1270,45),(1278,385),(140,392)]),
 'milli_orta_oq':(131,[(135,405),(1275,400),(1283,738),(140,742)]),
 'reyka_oq':(132,[(160,5),(1278,2),(1278,318),(162,320)]),
 'milli_labirint_oq':(132,[(175,325),(1283,322),(1285,645),(178,648)]),
 'qoya_tosh_oq':(132,[(172,652),(1283,652),(1285,982),(172,985)]),
 'plitnyak_oq':(133,[(328,37),(1140,37),(1143,258),(325,258)]),
 'koltsa_past_oq':(133,[(318,265),(1142,268),(1145,500),(318,495)]),
 'naqsh_tor_oq':(133,[(295,497),(1145,503),(1150,752),(292,745)]),
}
W=4000
out=sys.argv[1]
cache={}
for name,(f,c) in P.items():
    if f not in cache: cache[f]=cv2.imread(f'/home/claude/agent/dsc/DSC00{f}.JPG', cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
    im=cache[f]
    src=np.float32([(x*S,y*S) for x,y in c])
    wt=np.hypot(*(src[1]-src[0])); hl=np.hypot(*(src[3]-src[0]))
    H=int(round(W*hl/wt))
    dst=np.float32([(0,0),(W,0),(W,H),(0,H)])
    M=cv2.getPerspectiveTransform(src,dst)
    r=cv2.warpPerspective(im,M,(W,H),flags=cv2.INTER_LANCZOS4)
    cv2.imwrite(f'{out}/{name}.png',r)
    print(name,W,H,round(W/H,2))
