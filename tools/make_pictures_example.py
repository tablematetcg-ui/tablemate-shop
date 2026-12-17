import json,os,cv2,numpy as np
from PIL import Image,ImageDraw
P=json.load(open('/home/claude/work/pics.json'));OUT='/home/claude/work/pic';os.makedirs(OUT,exist_ok=True)
boxes=['heroinesGC','op18box','illusBox9','pkm30ETB','pkm30KO','pkmPOcostco','pkmPOetb','pkmChzSPC','pkmDRblist']
def cut(k):
  im=np.array(Image.open(f'assets/ext/{k}.img').convert('RGB'));im=cv2.copyMakeBorder(im,6,6,6,6,cv2.BORDER_CONSTANT,value=(255,255,255))
  h,w=im.shape[:2];near=(im.min(2)>=251).astype(np.uint8)
  near=cv2.morphologyEx(near,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
  n,l=cv2.connectedComponents(near,connectivity=4);bg=(l==l[0,0])&(near==1)
  fg=(~bg).astype(np.uint8)
  n,l,st,_=cv2.connectedComponentsWithStats(fg);keep=np.isin(l,[i for i in range(1,n) if st[i,4]>0.01*h*w]).astype(np.uint8)
  def hull(m):
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);z=np.zeros_like(m)
    if c: cv2.fillConvexPoly(z,cv2.convexHull(np.vstack(c)),1)
    return z
  if k in('heroinesGC','illusBox9','pkm30ETB','pkmPOetb','pkmChzSPC','pkmPOcostco'): keep=hull(keep)
  if k=='pkm30KO':
    ys=np.where(keep)[0];c0=ys.min()+int(.125*(ys.max()-ys.min()));t=keep.copy();t[c0:]=0;b=keep.copy();b[:c0]=0;keep=hull(t)|hull(b)
  keep=cv2.erode(keep,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(keep*255,(3,3),0)
  ys,xs=np.where(keep);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
  o=Image.fromarray(np.dstack([im,a])[y0:y1,x0:x1]);o.thumbnail((720,840),Image.LANCZOS)
  o.save(f'{OUT}/{k}.webp',quality=86,method=6);return o
def card(k,src=None):
  im=Image.open(src or f'assets/ext/{k}.img').convert('RGB');im.thumbnail((600,860),Image.LANCZOS);w,h=im.size
  m=Image.new('L',(w*4,h*4),0);ImageDraw.Draw(m).rounded_rectangle((2,2,w*4-3,h*4-3),radius=int(w*4*.046),fill=255)
  im.putalpha(m.resize((w,h),Image.LANCZOS));im.save(f'{OUT}/{k}.webp',quality=82,method=6);return im
ims=[cut(k) for k in boxes]
o=Image.new('RGB',(5*300,2*350),'#e4eaf4')
for i,im in enumerate(ims):
  t=im.copy();t.thumbnail((270,320));o.paste(t,(i%5*300+15,i//5*350+15),t)
o.save('/tmp/boxes.png')
for k in P['pid']:
  if k not in boxes and k not in P['reuse'] and k!='a_luffyRD': card(k)
Image.open('assets/ext/t_mag.img').convert('RGB').crop((12,9,397,549)).save('/tmp/m.png');card('t_mag','/tmp/m.png')
print(sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))//1024,'KB',len(os.listdir(OUT)),max((os.path.getsize(f'{OUT}/{f}')//1024,f) for f in os.listdir(OUT)))

o=Image.new('RGB',(1600,800),'#e4eaf4')
for i,k in enumerate(['heroinesGC','illusBox9','pkm30KO','t_mag']):
  t=Image.open(f'{OUT}/{k}.webp');t.thumbnail((390,780));o.paste(t,(i*400+5,10),t)
o.save('/tmp/z.png')
