import numpy as np, io, base64, json
from PIL import Image
from scipy import ndimage as ndi
F={'Marea':'7f54842a','Brújula':'d09e57e3','Garfio':'599042c9','Sirena':'fecb4d6d','Roble':'c3842ce2'}
out={}
for n,f in F.items():
    a=np.asarray(Image.open(f'/mnt/user-data/uploads/{f}-image.jpg').convert('RGB')).astype(np.float32);H,W,_=a.shape
    bd=np.concatenate([a[:10].reshape(-1,3),a[-10:].reshape(-1,3),a[:,:10].reshape(-1,3),a[:,-10:].reshape(-1,3)]);bg=np.median(bd,0)
    d=np.sqrt(((a-bg)**2).sum(2));fg=d>(38 if n=='Brújula' else 20)
    lab,k=ndi.label(ndi.binary_dilation(fg,iterations=6));s=ndi.sum(fg,lab,range(1,k+1));l=np.argmax(s)+1
    m=ndi.binary_fill_holes((lab==l)&ndi.binary_dilation(fg,iterations=1));m=ndi.binary_opening(m,iterations=2)
    al=np.clip((d-(26 if n=='Brújula' else 10))/22,0,1);al=np.where(ndi.binary_dilation(m,iterations=2),al,0);al=np.where(ndi.binary_erosion(m,iterations=2),1,al)
    A=np.maximum(al[...,None],.05);rgb=np.where(((al>0)&(al<1))[...,None],np.clip((a-bg*(1-A))/A,0,255),a)
    if n=='Brújula':
        yy=np.arange(H)[:,None]>H*.76;al=np.where(yy&(d<62),0,al)
    ys,xs=np.where(al>.05);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    im=Image.fromarray(np.dstack([rgb,al*255])[y0:y1,x0:x1].astype(np.uint8),'RGBA')
    im.save(f'cp/{n}.png')
    def enc(i,w):
        i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS);b=io.BytesIO();i.save(b,'WEBP',quality=86,method=6);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
    bust=im.crop((0,0,im.width,int(im.height*.5)))
    out[n]={'f':enc(im,380),'b':enc(bust,300),'r':round(im.height/im.width,3)}
    print(n,im.size)
json.dump(out,open('cp.json','w'),separators=(',',':'))
bg=Image.new('RGBA',(2000,520),(90,160,120,255))
for i,n in enumerate(F):
    im=Image.open(f'cp/{n}.png');im.thumbnail((380,500));bg.alpha_composite(im,(i*400+10,10))
bg.save('cp_prev.png')
