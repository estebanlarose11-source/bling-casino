import sys;from PIL import Image
f=sys.argv[2:];im=[Image.open(x).convert('RGB') for x in f];w=960;h=540;n=len(im);c=2;S=Image.new('RGB',(w*c,h*((n+c-1)//c)))
for i,x in enumerate(im): S.paste(x.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(sys.argv[1],quality=88)
