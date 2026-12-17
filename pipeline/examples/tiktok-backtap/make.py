import math, os, subprocess, sys, json
import numpy as np, soundfile as sf, cairocffi as cairo
W,H,FPS,SR=1080,1920,30,48000
BG=(.06,.08,.13);WHITE=(.97,.98,1);MUTED=(.62,.67,.78);ORANGE=(1,.55,.2);GREEN=(.25,.85,.5);BLUE=(.35,.65,1);PANEL=(.13,.165,.25);INK=(.07,.08,.12)
LINES=["Your iPhone has a button you can't see, and it's turned off.",
"Tap it twice, and it takes a screenshot.",
"Tap it three times, and your flashlight turns on.",
"Nothing happened? You have to switch it on.",
"Open Settings, Accessibility, then Touch, and scroll down to Back Tap.",
"Set double tap to screenshot, and triple tap to flashlight.",
"Got a Pixel? Look for Quick Tap, under Gestures.",
"Now go show a friend, because..."]
HEAD=[("YOUR PHONE HAS A","SECRET BUTTON"),("2 TAPS","SCREENSHOT"),("3 TAPS","FLASHLIGHT"),("WHY IT DOES NOTHING","IT'S SWITCHED OFF"),("TURN IT ON","SAVE THIS PATH"),("PICK WHAT IT DOES","2 TAPS OR 3 TAPS"),("ON A GOOGLE PIXEL","IT'S QUICK TAP"),("YOUR PHONE HAS A","SECRET BUTTON")]
def synth():
    from kokoro_onnx import Kokoro
    k=Kokoro("/home/claude/voices/kokoro/kokoro-v1.0.onnx","/home/claude/voices/kokoro/voices-v1.0.bin")
    for i,l in enumerate(LINES):
        a,sr=k.create(l,voice="af_heart",speed=1.12,lang="en-us"); sf.write(f"v{i}.wav",a,sr)
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f"v{i}.wav","-af","silenceremove=start_periods=1:start_threshold=-45dB","-ar",str(SR),"-ac","1",f"w{i}.wav"],check=True)
if not os.path.exists("w7.wav"): synth()
A=[sf.read(f"w{i}.wav")[0] for i in range(len(LINES))]
GAP=[.10,.30,.45,.08,.15,.15,.15,0.0]
D=[len(a)/SR+g for a,g in zip(A,GAP)]; ST=[sum(D[:i]) for i in range(len(D))]; TOTAL=sum(D)
def wordtimes(i):
    ws=LINES[i].split(); wt=[len(w)+2+(3 if w[-1] in",.?" else 0) for w in ws]; s=sum(wt); L=len(A[i])/SR; o=[];c=0
    for w,x in zip(ws,wt): o.append((w,c/s*L)); c+=x
    return o
WT=[wordtimes(i) for i in range(len(LINES))]
def at(i,word,n=0): return [t for w,t in WT[i] if w.lower().strip(",.?")==word][n]
TAPS=[(0,.35),(0,at(0,"button")),(1,at(1,"twice")-.05),(1,at(1,"twice")+.22),(2,at(2,"three")-.1),(2,at(2,"three")+.14),(2,at(2,"three")+.38)]
SHOT=at(1,"screenshot")-.05; LIGHT=at(2,"flashlight")
NAV=[at(4,"settings")+.3,at(4,"accessibility")+.6,at(4,"touch")+.35,at(4,"back")+.35]
SET=[at(5,"screenshot")+.25,at(5,"flashlight")+.25]
cl=lambda x,a=0,b=1:max(a,min(b,x)); ease=lambda x:1-(1-cl(x))**3
def back(x): x=cl(x); return max(.02,1+2.2*(x-1)**3+1.2*(x-1)**2)
def rr(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def tx(c,s,x,y,z,col=WHITE,al="c",a=1,bold=True,maxw=None):
    c.select_font_face("Inter",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL);c.set_font_size(z)
    w=c.text_extents(s)[4]
    if maxw and w>maxw: z*=maxw/w;c.set_font_size(z);w=maxw
    c.set_source_rgba(*col,a);c.move_to(x-(w/2 if al=="c" else w if al=="r" else 0),y);c.show_text(s);c.new_path();return w
PX,PY,PW,PH=270,400,540,960
CX,CY=540,PY+PH/2
def rowlist(c,title,rows,hl=None,hp=0,vals=None,off=0):
    tx(c,title,PX+44+off,PY+150,46,INK,"l")
    for i,r in enumerate(rows):
        y=PY+190+i*104
        rr(c,PX+30+off,y,PW-60,92,22)
        c.set_source_rgb(*((1,.86,.72) if hl==i and hp>0 else (1,1,1)));c.fill()
        v=vals[i] if vals else "›"
        tx(c,v,PX+PW-52+off,y+57,28 if vals else 40,(ORANGE if vals and v!="None" else (.6,.63,.7)),"r")
        tx(c,r,PX+56+off,y+58,32,INK,"l",maxw=PW-(270 if vals else 160))
        if hl==i and hp>0:
            rr(c,PX+30+off,y,PW-60,92,22);c.set_source_rgba(*ORANGE,cl(hp*3));c.set_line_width(6);c.stroke()
def phone_front(c,draw,bg=(.93,.94,.97)):
    rr(c,PX-14,PY-14,PW+28,PH+28,92);c.set_source_rgb(.03,.035,.05);c.fill_preserve();c.set_source_rgb(.35,.4,.52);c.set_line_width(5);c.stroke()
    c.save();rr(c,PX,PY,PW,PH,78);c.clip();c.set_source_rgb(*bg);c.paint();draw(c);c.restore()
    rr(c,CX-70,PY+26,140,36,18);c.set_source_rgb(0,0,0);c.fill()
def phone_back(c,light=0):
    g=cairo.LinearGradient(PX,PY,PX+PW,PY+PH);g.add_color_stop_rgb(0,.36,.47,.66);g.add_color_stop_rgb(1,.17,.23,.36)
    rr(c,PX-14,PY-14,PW+28,PH+28,92);c.set_source(g);c.fill_preserve();c.set_source_rgb(.55,.64,.8);c.set_line_width(5);c.stroke()
    rr(c,PX+24,PY+24,230,230,60);c.set_source_rgba(0,0,0,.28);c.fill()
    for x,y in((84,86),(84,192),(186,139)):
        c.arc(PX+24+x-5,PY+24+y-24,44,0,7);c.set_source_rgb(.05,.06,.09);c.fill();c.arc(PX+24+x-5,PY+24+y-24,24,0,7);c.set_source_rgb(.14,.2,.34);c.fill();c.arc(PX+10+x,PY-10+y,7,0,7);c.set_source_rgba(1,1,1,.5);c.fill()
    c.arc(PX+206,PY+64,15,0,7);c.set_source_rgb(*( (1,.97,.8) if light else (.75,.72,.6)));c.fill()
TX,TY=CX,CY+90
def finger(c,x,y,press):
    c.save();c.translate(x,y);s=1-.07*press;c.scale(s,s);c.rotate(-.5)
    c.save();c.translate(12,18);rr(c,-58,-30,116,1600,58);c.set_source_rgba(0,0,0,.25);c.fill();c.restore()
    g=cairo.LinearGradient(-58,0,58,0);g.add_color_stop_rgb(0,.98,.79,.65);g.add_color_stop_rgb(1,.86,.62,.48)
    rr(c,-58,-40,116,1600,58);c.set_source(g);c.fill()
    rr(c,-34,-26,68,78,32);c.set_source_rgba(1,.92,.87,.75);c.fill();c.restore()
def ripple(c,x,y,d,col=ORANGE):
    if 0<=d<.5:
        for k in(0,.12):
            e=(d-k)/.38
            if 0<=e<1: c.arc(x,y,40+190*ease(e),0,7);c.set_source_rgba(*col,(1-e)*.9);c.set_line_width(12*(1-e)+2);c.stroke()
def target(c,t):
    p=.5+.5*math.sin(t*9);c.arc(TX,TY,84+8*p,0,7);c.set_source_rgba(*ORANGE,.16+.12*p);c.fill_preserve();c.set_source_rgba(*ORANGE,.95);c.set_line_width(7);c.set_dash([26,18],t*60);c.stroke();c.set_dash([])
def home(c):
    g=cairo.LinearGradient(0,PY,0,PY+PH);g.add_color_stop_rgb(0,.28,.3,.62);g.add_color_stop_rgb(1,.95,.5,.35);c.set_source(g);c.paint()
    tx(c,"9:41",CX,PY+250,120,WHITE,bold=True)
    cols=[ORANGE,GREEN,BLUE,(.95,.4,.5),(.6,.5,.95),(.98,.8,.3),(.4,.8,.85),(.85,.87,.92)]
    for i in range(16):
        rr(c,PX+46+(i%4)*118,PY+370+(i//4)*128,90,90,24);c.set_source_rgb(*cols[i*5%8]);c.fill()
def frame(T):
    i=max(k for k in range(len(ST)) if T>=ST[k]-1e-6);t=T-ST[i]
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
    lit=0
    if i==2 and t>=LIGHT: lit=cl((t-LIGHT)/.08)
    g=cairo.RadialGradient(540,880,60,540,880,1150);g.add_color_stop_rgb(0,.12+.25*lit,.17+.22*lit,.3+.02*lit);g.add_color_stop_rgb(1,*BG);c.set_source(g);c.paint()
    last=max([T-(ST[b]+x) for b,x in TAPS if T>=ST[b]+x]+[9],key=lambda v:-v)
    fut=[ST[b]+x-T for b,x in TAPS if ST[b]+x>T]
    shake=0 if last>.2 else math.sin(last*70)*7*(1-last/.2)
    if i==7: shake=0
    c.save()
    pop=1+.035*(1-ease(t/.25)) if i else 1
    c.translate(540+shake,880);c.scale(pop,pop);c.translate(-540,-880)
    isback=i in(0,2,7) or(i==1 and t<SHOT-.12)
    if i==3: # flip, taps that do nothing
        phone_back(c);target(c,T)
    elif isback:
        phone_back(c,lit)
        if lit:
            g=cairo.RadialGradient(PX+206,PY+64,8,PX+206,PY+64,760);g.add_color_stop_rgba(0,1,.98,.85,.95*lit);g.add_color_stop_rgba(.25,1,.93,.6,.5*lit);g.add_color_stop_rgba(1,1,.9,.5,0);c.set_source(g);c.paint()
        target(c,T)
        ripple(c,TX,TY,last)
        lift=1
        if last<.12: lift=last/.12*.6
        elif fut and fut[0]<.14: lift=fut[0]/.14*.6
        enter=0 if i else 60*(1-ease(T/.25))
        if i==7: enter=520*(1-ease(t/.5))+0; lift=.6+.4*math.sin(0)
        finger(c,TX+10+lift*34+enter,TY+6+lift*46+enter,1-lift)
    elif i==1:
        phone_front(c,home)
        d=t-SHOT
        if d>.12:
            e=ease((d-.12)/.4);c.save();k=1-.68*e
            c.translate(PX+26*e,PY+(PH-PH*k-40)*e);c.scale(k,k);rr(c,0,0,PW,PH,78);c.clip();c.translate(-PX,-PY);home(c);c.restore()
            c.save();c.translate(PX+26*e,PY+(PH-PH*k-40)*e);c.scale(k,k);rr(c,0,0,PW,PH,78);c.set_source_rgb(1,1,1);c.set_line_width(22*e+.1);c.stroke();c.restore()
            if d>.45:
                rr(c,PX+230,PY+PH-190,270,96,48);c.set_source_rgb(*GREEN);c.fill();tx(c,"Saved!",PX+365,PY+PH-126,46,INK)
    elif i==4:
        pages=[("Settings",["Wi-Fi","Battery","Accessibility","Camera","Privacy"]),("Accessibility",["Display & Text","Motion","Touch","Face ID","Keyboards"]),("Touch",["Haptic Touch","Tap to Wake","Shake to Undo","Back Tap"])]
        n=sum(t>=x for x in NAV[1:]);n=min(n,2) if t<NAV[3] else 2
        hit=[2,2,3][n];ht=NAV[n+1]; 
        n0=n;sl=0
        since=t-(NAV[n] if n else 0)
        def dr(c):
            off=PW*(1-ease(since/.22)) if n else 0
            if off>1 and n: rowlist(c,*pages[n-1],off=off-PW)
            hp=cl((t-(ht-.45))/.2) if t>ht-.45 else 0
            rowlist(c,*pages[n],hl=hit,hp=hp,off=off)
        phone_front(c,dr)
        fy=PY+190+hit*104+50;ap=ease((t-(ht-.55))/.35);pr=cl(1-abs(t-(ht-.08))/.1)
        finger(c,PX+400+(1-ap)*260,fy+(1-ap)*260,pr);ripple(c,PX+400,fy,t-(ht-.08))
    elif i==5:
        a,b=t>=SET[0],t>=SET[1]
        def dr(c): rowlist(c,"Back Tap",["Double Tap","Triple Tap"],hl=(1 if a else 0),hp=1,vals=["Screenshot" if a else "None","Flashlight" if b else "None"])
        phone_front(c,dr)
        for k,(ok,tt,lab) in enumerate([(a,SET[0],"2 taps = screenshot"),(b,SET[1],"3 taps = flashlight")]):
            if ok:
                e=back((t-tt)/.3);c.save();c.translate(CX,PY+530+k*170);c.scale(e,e);rr(c,-225,-62,450,124,34);c.set_source_rgb(*GREEN);c.fill();tx(c,lab,0,15,40,INK);c.restore()
    elif i==6:
        def dr(c):
            rowlist(c,"Gestures",["Quick Tap","Flip camera for selfie","Tap to check phone"],hl=0,hp=cl((t-at(6,"quick"))*4) if t>at(6,"quick") else 0)
            tx(c,"Settings › System › Gestures",CX,PY+570,32,(.35,.38,.48))
        phone_front(c,dr,(.9,.94,.92))
    if i==3:
        e=back((t-.15)/.3)
        c.save();c.translate(CX,TY);c.scale(e,e);c.rotate(-.08);rr(c,-190,-90,380,180,40);c.set_source_rgb(.98,.33,.33);c.fill();tx(c,"OFF",0,46,130);c.restore()
    c.restore()
    # tap counter
    if i in(1,2) and isback and not lit:
        n=sum(1 for b,x in TAPS if b==i and t>=x)
        if n: 
            e=back(last/.15) if last<.15 else 1
            c.save();c.translate(850,560);c.scale(e,e);c.arc(0,0,92,0,7);c.set_source_rgb(*ORANGE);c.fill();tx(c,str(n),0,44,124,INK);c.restore()
    # headline
    h1,h2=HEAD[i];e=ease(t/.18) if i not in(0,) else 1
    c.set_source_rgba(.04,.05,.09,.72*lit);rr(c,70,170,940,200,36);c.fill();tx(c,h1,540,232-18*(1-e),54,WHITE,a=e);tx(c,h2,540,338,100,ORANGE,a=e,maxw=940)
    # captions: 2-4 word groups, current word lit
    ws=WT[i];groups=[];cur=[]
    for w in ws:
        cur.append(w)
        if len(cur)==4 or w[0][-1] in ",.?": groups.append(cur);cur=[]
    if cur: groups.append(cur)
    gi=max(k for k in range(len(groups)) if t>=groups[k][0][1]-1e-6 or k==0);gp=groups[gi]
    c.select_font_face("Inter",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);z=72;c.set_font_size(z)
    sp=20;wd=[c.text_extents(w)[4] for w,_ in gp];tot=sum(wd)+sp*(len(gp)-1)
    if tot>900: z*=900/tot;sp*=900/tot;c.set_font_size(z);wd=[c.text_extents(w)[4] for w,_ in gp];tot=sum(wd)+sp*(len(gp)-1)
    x=520-tot/2;y=1490
    rr(c,x-34,y-82,tot+68,118,30);c.set_source_rgba(.02,.03,.05,.88);c.fill()
    act=max([k for k in range(len(gp)) if t>=gp[k][1]] or [0])
    for k,(w,_) in enumerate(gp): tx(c,w,x,y,z,ORANGE if k==act else WHITE,"l");x+=wd[k]+sp
    tx(c,"PATFIXIT",540,128,34,MUTED)
    if i==1 and 0<=t-SHOT<.22: c.set_source_rgba(1,1,1,1-(t-SHOT)/.22);c.paint()
    return s
def audio():
    n=int(TOTAL*SR)+SR;v=np.zeros(n);fx=np.zeros(n);rng=np.random.default_rng(1)
    def put(b,t,x):
        k=int(t*SR);m=min(len(x),n-k);b[k:k+m]+=x[:m]
    e=lambda d,k:np.exp(-np.arange(int(d*SR))/SR*k);tt=lambda d:np.arange(int(d*SR))/SR
    tap=lambda:(np.sin(2*np.pi*(150+120*e(.12,60))*tt(.12))*e(.12,38)*.9+rng.normal(0,1,int(.12*SR))*e(.12,160)*.35)*.55
    clk=lambda:rng.normal(0,1,int(.05*SR))*e(.05,120)*.4
    for a,s in zip(A,ST): put(v,s,a)
    for b,x in TAPS: put(fx,ST[b]+x,tap())
    put(fx,ST[1]+SHOT,clk());put(fx,ST[1]+SHOT+.08,clk())
    put(fx,ST[2]+LIGHT,np.sin(2*np.pi*1400*tt(.06))*e(.06,70)*.3)
    for x in NAV[1:]: put(fx,ST[4]+x-.08,np.sin(2*np.pi*900*tt(.05))*e(.05,90)*.3)
    for k,x in enumerate(SET): put(fx,ST[5]+x,np.sin(2*np.pi*(880+k*300)*tt(.25))*e(.25,16)*.25)
    put(fx,ST[3]+.15,np.sin(2*np.pi*110*tt(.3))*e(.3,12)*.5)
    m=np.zeros(n);bt=60/104;k=0
    while k*bt<TOTAL:
        put(m,k*bt,np.sin(2*np.pi*(48+60*e(.2,40))*tt(.2))*e(.2,18)*.5)
        put(m,(k+.5)*bt,rng.normal(0,1,int(.04*SR))*e(.04,130)*.1)
        f=[110,110,130.8,98][(k//4)%4]; put(m,k*bt+(bt*.75 if k%2 else 0),np.sin(2*np.pi*f*2*tt(.3))*e(.3,10)*.22);k+=1
    o=v+fx*.8+m*.22;o=o[:int(round(TOTAL*FPS))*SR//FPS];sf.write("mix.wav",o/np.abs(o).max()*.95,SR)
if __name__=="__main__":
    N=int(round(TOTAL*FPS));print("dur",TOTAL,"words",sum(len(l.split()) for l in LINES),[round(x,2) for x in ST])
    if sys.argv[1]=="stills":
        for j,(b,x) in enumerate([(0,0),(1,TAPS[3][1]+.05),(1,SHOT+.7),(2,LIGHT+.3),(3,.7),(4,NAV[1]-.1),(4,NAV[3]-.05),(5,SET[1]+.4),(6,1.6),(7,D[7]-.04)]): frame(ST[b]+x).write_to_png(f"s{j}.png")
        subprocess.run("ffmpeg -loglevel error -y -i s%d.png -vf scale=432:-1,tile=5x2:padding=6 sheet.png",shell=True,check=True)
    else:
        audio();out=sys.argv[1]
        p=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r","30","-i","-","-i","mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","tmp.mp4"],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(bytes(frame(f/FPS).get_data()))
        p.stdin.close();assert p.wait()==0;os.replace("tmp.mp4",out)
