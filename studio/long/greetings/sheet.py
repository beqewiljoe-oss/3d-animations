import sys,glob; from PIL import Image,ImageDraw
F=sorted(glob.glob(sys.argv[1]+'/*.jpg')); n=int(sys.argv[3]) if len(sys.argv)>3 else 5; w=1900//n; h=w*9//16; im=Image.new('RGB',(n*w,-(-len(F)//n)*h))
for i,f in enumerate(F): a=Image.open(f).resize((w,h)); ImageDraw.Draw(a).text((5,h-14),f[-9:-4],fill='white',stroke_width=2,stroke_fill='black'); im.paste(a,(i%n*w,i//n*h))
im.save(sys.argv[2])
