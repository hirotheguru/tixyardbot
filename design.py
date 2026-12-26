import random,math
from PIL import Image,ImageDraw,ImageFont,ImageChops
# background, panel, accent, text on background, text on panel
PALETTES=[((232,222,200),(24,62,46),(226,168,48),(24,62,46),(244,236,218)),
          ((18,34,30),(126,230,180),(255,206,61),(244,236,218),(14,40,30)),
          ((214,78,52),(250,238,214),(24,62,46),(255,246,230),(60,30,20)),
          ((36,40,92),(255,206,61),(255,110,140),(255,255,255),(36,30,60))]
def draw(path,title,lines,footer,seed):
    r=random.Random(seed); bg,panel,acc,ink,onp=r.choice(PALETTES)
    im=Image.new("RGB",(1080,1350),bg); d=ImageDraw.Draw(im)
    motif=r.choice(["confetti","rays","rings","bunting"])
    if motif=="rays":
        for a in range(0,360,20): d.pieslice([-460,-330,1540,1670],a,a+8,fill=acc)
    if motif=="rings":
        for x,y in [(80,120),(1000,1220)]:
            for k in range(60,380,70): d.ellipse([x-k,y-k,x+k,y+k],outline=acc,width=14)
    if motif=="confetti":
        for _ in range(220):
            x,y=r.randrange(1080),r.randrange(1350)
            d.line([x,y,x+r.randint(-26,26),y+r.randint(-26,26)],fill=r.choice([acc,panel]),width=11)
    if motif=="bunting":
        for i in range(12):
            d.polygon([(i*90,30),(i*90+90,30),(i*90+45,150)],fill=[acc,panel][i%2])
    def rough(box):
        x0,y0,x1,y1=box; pts=[]
        for (a,b),(c,e) in zip([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(x1,y0),(x1,y1),(x0,y1),(x0,y0)]):
            pts+=[(a+(c-a)*i/14+r.uniform(-7,7),b+(e-b)*i/14+r.uniform(-7,7)) for i in range(14)]
        d.polygon(pts,fill=panel)
    rough((60,240,1020,1100))
    def text(y,t,size,color,font="DejaVuSerif-Bold.ttf"):
        while True:
            f=ImageFont.truetype(font,size)
            if d.textlength(t,font=f)<=860 or size<24: break
            size-=4
        d.text((540,y),t,font=f,fill=color,anchor="mm")
    words=title.upper().split(); y=420
    rows=[" ".join(words[:(len(words)+1)//2])," ".join(words[(len(words)+1)//2:])]
    for row in filter(None,rows): text(y,row,150,onp); y+=160
    y=790
    for line in lines: text(y,line,58,onp); y+=95
    d.rectangle([60,1170,1020,1290],fill=acc)
    text(1230,footer,48,(20,30,25))
    grain=Image.effect_noise((1080,1350),24).point(lambda v:min(255,v+127))
    ImageChops.multiply(im,Image.merge("RGB",[grain]*3)).save(path,"JPEG",quality=92)
