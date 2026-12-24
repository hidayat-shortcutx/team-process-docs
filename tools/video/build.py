"""Usage: python3 build.py <outdir> <prefix> <sectionid> ...   (prefix: s, dmm, mm, ecm)
Reads voiceover/<file>.aiff + .txt, renders scene cards with captions, writes videos/<name>.mp4"""
import sys,os,re,subprocess
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.abspath(os.path.join(HERE,"../.."))
sys.path.insert(0,HERE)
from scenes import ROLES
VO=ROOT+"/voiceover";W,H,FPS=1280,720,10
PAPER=(246,241,233);INK=(21,18,18);RED=(179,38,45);GREY=(110,102,96);CARD=(255,252,247)
F=lambda p,s:ImageFont.truetype(p,s)
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf";SANS="/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf";SANSB="/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
def wrap(d,t,f,w):
    lines=[];cur=''
    for x in t.split():
        n=(cur+' '+x).strip()
        if d.textlength(n,font=f)<=w:cur=n
        else:lines.append(cur);cur=x
    if cur:lines.append(cur)
    return lines
def sents(t):return [x.strip() for x in re.split(r'(?<=[.!?])\s+',t) if x.strip()]
def ease(x):x=max(0,min(1,x));return 1-(1-x)**3
def frame(label,num,title_size,scene,narr,t,dur,tt,total):
    kind,head,items=scene
    im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,8],fill=(225,218,208));d.rectangle([0,0,int(W*tt/total),8],fill=RED)
    d.text((64,34),"SHORTCUTX  ·  "+label,font=F(SANSB,16),fill=GREY);d.text((W-64,34),f"SECTION {num}",font=F(SANSB,16),fill=RED,anchor="ra")
    off=int((1-ease(t/0.6))*24)
    if kind=="title":
        d.text((64,150+off),num,font=F(SERIF,200),fill=(228,200,196))
        hf=F(SERIF,64 if len(head)<28 else 46);d.text((64,380+off),head,font=hf,fill=INK);d.rectangle([64,470,164,476],fill=RED);d.text((64,500),items[0],font=F(SANS,28),fill=GREY)
    else:
        d.text((64,100+off),head,font=F(SERIF,52),fill=INK);d.rectangle([64,176,144,181],fill=RED)
        n=len(items);y=230;gap=min(110,330//max(n,1)+10)
        for i,it in enumerate(items):
            ai=ease((t-(0.8+i*(dur-1.5)/max(n,1)*0.8))/0.5)
            if ai<=0:continue
            xo=int((1-ai)*60);x0=64+xo;h=gap-14
            d.rounded_rectangle([x0,y,W-64+xo//2,y+h],radius=14,fill=CARD,outline=(225,218,208),width=2);d.rectangle([x0,y,x0+8,y+h],fill=RED)
            d.text((x0+32,y+h//2),it,font=F(SANSB,30),fill=INK,anchor="lm");y+=gap
    ss=sents(narr);L=[len(s) for s in ss];tot=sum(L);acc=0;cur=ss[-1]
    for s,l in zip(ss,L):
        acc+=l/tot*dur
        if t<=acc:cur=s;break
    cf=F(SANS,26);lines=wrap(d,cur,cf,W-160)[-3:];by=H-40-len(lines)*34
    d.rectangle([0,by-16,W,H],fill=INK)
    for i,l in enumerate(lines):d.text((W//2,by+i*34),l,font=cf,fill=(255,255,255),anchor="ma")
    return im
def dur_of(f):return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
def build(out,prefix,sid):
    role=ROLES[prefix];secs=role['sections']
    idx=[i for i,s in enumerate(secs) if s[0]==sid][0];_,title,scenes=secs[idx]
    num=f"{idx+1:02d}"
    key=f"s{sid}" if prefix=="s" else f"{prefix}_{sid}"
    names=[f"{key}_scene{i}" for i in range(1,len(scenes)+1)]
    files=[f"{VO}/{n}.aiff" for n in names];narr=[open(f"{VO}/{n}.txt").read().strip() for n in names]
    pad=0.7;durs=[dur_of(f)+pad for f in files];os.makedirs(out,exist_ok=True)
    inputs=[];filt=""
    for i,f in enumerate(files):inputs+=["-i",f];filt+=f"[{i}:a]aresample=44100,apad=pad_dur={pad}[a{i}];"
    filt+="".join(f"[a{i}]" for i in range(len(files)))+f"concat=n={len(files)}:v=0:a=1[o]"
    wav=f"{out}/{key}.wav";subprocess.run(["ffmpeg","-y","-loglevel","error"]+inputs+["-filter_complex",filt,"-map","[o]",wav],check=True)
    total=sum(durs);fd=f"{out}/{key}_f";os.makedirs(fd,exist_ok=True);n=0;t0=0
    for sc,nr,dur in zip(scenes,narr,durs):
        for k in range(int(dur*FPS)):
            frame(role['label'],num,0,sc,nr,k/FPS,dur,t0+k/FPS,total).save(f"{fd}/{n:05d}.jpg",quality=85);n+=1
        t0+=dur
    name=f"ecommerce_executive_section{sid}" if prefix=="s" else f"{prefix}_{sid}"
    mp4=f"{out}/{name}.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",f"{fd}/%05d.jpg","-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-crf","25","-preset","fast","-r","15","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",mp4],check=True)
    subprocess.run(["rm","-rf",fd]);print(name,round(total),"s",os.path.getsize(mp4)//1024,"KB",flush=True)
if __name__=="__main__":
    for sid in sys.argv[3:]:build(sys.argv[1],sys.argv[2],sid)
