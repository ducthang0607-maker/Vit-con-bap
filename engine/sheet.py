import sys, glob
from PIL import Image
fs=sys.argv[2:]; out=sys.argv[1]
ims=[Image.open(f) for f in fs]
w=960 if ims[0].width>ims[0].height else 360
ims=[im.resize((w,int(im.height*w/im.width))) for im in ims]
cols=2 if w==960 else 5
rows=(len(ims)+cols-1)//cols; h=ims[0].height
s=Image.new('RGB',(cols*w,rows*h),'white')
for i,im in enumerate(ims): s.paste(im,((i%cols)*w,(i//cols)*h))
s.save(out)
