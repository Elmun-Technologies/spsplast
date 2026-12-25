# Skameyka betlari: 6 qolip panel (16-21, 15-bet kichik rasmlari) va 5 natija sahnasi. args: in.pdf out.pdf
import sys,io,pikepdf,cv2,numpy as np
from PIL import Image
sys.path.insert(0,sys.path[0]);import tone
ST=dict(klassik=275,usimlik=276,panjara=277,royal=278,komfort=279,modern=280);SC=dict(klassik=204,usimlik=288,royal=298,komfort=303,modern=308)
p=pikepdf.open(sys.argv[1])
def put(n,a,q=93):
    o=p.get_object(n,0);print(n,int(o.Width),int(o.Height),'->',a.shape[1],a.shape[0],len(o.read_raw_bytes()),end=' ')
    b=io.BytesIO();Image.fromarray(a[...,::-1]).save(b,'JPEG',quality=q,subsampling=0,optimize=True)
    o.write(b.getvalue(),filter=pikepdf.Name.DCTDecode);o.Width,o.Height=a.shape[1],a.shape[0];o.ColorSpace=pikepdf.Name.DeviceRGB;o.BitsPerComponent=8
    for k in('/SMask','/Decode','/DecodeParms'):
        if k in o: print('!',k,end=' ');del o[k]
    print(len(b.getvalue()))
for k,n in ST.items():
    a=np.asarray(tone.studio(k,2000,1875));a=np.clip(a,0,255).astype(np.uint8);cv2.imwrite(f'{sys.path[0]}/cut/{k}_st.png',a);put(n,a)
for k,n in SC.items(): put(n,cv2.imread(f'{sys.path[0]}/cut/{k}_sc.png'),92)
p.save(sys.argv[2],object_stream_mode=pikepdf.ObjectStreamMode.generate)
