from PIL import Image, ImageDraw, ImageFont
import json,sys
P=None  # folder of <key>.png card pictures, set by main()
F=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
TW,TH=170,237; CAP=44; GAP=12; LW=190
def tile(key,l1,l2):
    im=Image.new('RGB',(TW,TH+CAP),'white'); d=ImageDraw.Draw(im)
    if key:
        c=Image.open(P+key+'.png').convert('RGB'); c.thumbnail((TW,TH)); im.paste(c,((TW-c.width)//2,(TH-c.height)//2))
    else:
        d.rectangle([4,4,TW-5,TH-5],outline='#bbb',width=2); d.multiline_text((TW//2,TH//2),'No picture\n(not tracked)',font=F(14),fill='#888',anchor='mm',align='center')
    d.text((TW//2,TH+4),l1,font=F(13,True),fill='#111',anchor='ma'); d.text((TW//2,TH+23),l2,font=F(12),fill='#555',anchor='ma')
    return im
def sheet(title,rows,out,W=1560):
    HDR=56
    # flow layout: each group = header + tiles in one line (wraps internally if wider than W)
    groups=[]
    maxper=(W-40)//(TW+GAP)
    for lab,sub,tiles in rows:
        for k in range(0,len(tiles),maxper):
            chunk=tiles[k:k+maxper]
            gw=len(chunk)*(TW+GAP)+GAP
            L=lab if k==0 else lab+' (cont.)';SB=(sub if k==0 else '').replace('\n',', ')
            dd=ImageDraw.Draw(Image.new('RGB',(1,1)))
            tw=dd.textlength(L,font=F(20,True))+dd.textlength(SB,font=F(16))+40
            groups.append((L,SB,chunk,int(max(gw,200,tw))))
    lines=[];cur=[];x=20
    for g in groups:
        if cur and x+g[3]>W-20: lines.append(cur);cur=[];x=20
        cur.append((x,g));x+=g[3]+14
    if cur: lines.append(cur)
    GH=HDR+TH+CAP+GAP+6
    H=70+len(lines)*(GH+14)+10
    im=Image.new('RGB',(W,H),'#f4f2ee'); d=ImageDraw.Draw(im)
    d.text((20,22),title,font=F(28,True),fill='#111')
    y=70
    for ln in lines:
        for x,(lab,sub,tiles,gw) in ln:
            d.rounded_rectangle([x,y,x+gw,y+GH],radius=12,fill='white')
            d.text((x+12,y+12),lab,font=F(20,True),fill='#111')
            d.text((x+12+d.textlength(lab,font=F(20,True))+10,y+15),sub.replace('\n',', '),font=F(16),fill='#444')
            for i,t in enumerate(tiles):
                im.paste(tile(*t),(x+GAP+i*(TW+GAP),y+HDR))
        y+=GH+14
    im=im.crop((0,0,W,y)); im.save(out); print(out,im.size)

def main():
    """picture_sheets.py SPEC.json PICS_DIR OUT_DIR
    SPEC = {"date":"Dec 12","sales":[[label,sub,[[picKey or null,line1,line2],...]],...],"buys":[...],"trades":[...]}
    Writes sales.jpg, buys.jpg, trades.jpg (quality 88) for the recap doc."""
    global P
    spec=json.load(open(sys.argv[1]));P=sys.argv[2].rstrip('/')+'/';out=sys.argv[3].rstrip('/')+'/'
    for k,title in (('sales','Sales'),('buys','Purchases'),('trades','Trades')):
        rows=spec.get(k) or []
        if not rows: continue
        sheet(f"{title}, {spec['date']}",[tuple(r[:2])+([tuple(t) for t in r[2]],) for r in rows],out+k+'.png')
        Image.open(out+k+'.png').convert('RGB').save(out+k+'.jpg',quality=88)
if __name__=='__main__': main()
