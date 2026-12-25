# 22-25-betlar: mahsulot rasmining deyarli oq foni -> toza oq (kartochka bilan bir xil). args: in out
import sys,io,pikepdf,cv2,numpy as np
from PIL import Image
p=pikepdf.open(sys.argv[1]);seen=set()
for n in range(21,25):
    st=[p.pages[n].Resources]
    while st:
        r=st.pop()
        for k,o in dict(r.get('/XObject',{})).items():
            if o.objgen in seen: continue
            seen.add(o.objgen)
            if o.Subtype=='/Form':
                if '/Resources' in o: st.append(o.Resources)
                continue
            if int(o.Width)<500 or '/SMask' in o: continue
            a=np.asarray(pikepdf.PdfImage(o).as_pil_image().convert('RGB')).astype(np.float32)
            bd=np.concatenate([a[:6].reshape(-1,3),a[:, :6].reshape(-1,3),a[:,-6:].reshape(-1,3)]);v=np.percentile(bd,20,0)
            if v.min()<200: print(n+1,k,o.objgen,'skip',v);continue
            t=np.clip((cv2.GaussianBlur(a,(0,0),2).min(2)-(v.min()-22))/18,0,1)[...,None];b=a*(1-t)+np.clip(a*255/np.minimum(v,254)+1.5,0,255)*t
            bio=io.BytesIO();Image.fromarray((b+.5).clip(0,255).astype(np.uint8)).save(bio,'JPEG',quality=93,subsampling=0,optimize=True)
            print(n+1,k,o.objgen,a.shape,v,len(o.read_raw_bytes()),len(bio.getvalue()))
            o.write(bio.getvalue(),filter=pikepdf.Name.DCTDecode);o.ColorSpace=pikepdf.Name.DeviceRGB;o.BitsPerComponent=8
            if '/Decode' in o: del o['/Decode']
            if '/DecodeParms' in o: del o['/DecodeParms']
p.save(sys.argv[2],object_stream_mode=pikepdf.ObjectStreamMode.generate)
