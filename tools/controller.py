"""Controller legend in the tutorial images, additive red/white PSMT8."""
from locations import render,Path,np,Image,json,g,hashlib
from PIL import ImageFilter

def controller(packed,write):
 data=json.loads(Path('work/translation/en/controller.en.json').read_text())
 _,pic=render(data['label'])
 mask=Image.new('L',(80,30))
 mask.paste(pic.crop(pic.getbbox()).resize((68,17),Image.Resampling.LANCZOS),(6,6))
 halo=np.asarray(mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.4)))
 alpha=np.asarray(mask,dtype=float)/255
 pixels=np.where(halo<2,254,np.rint(75-halo*.29))
 pixels=np.where(alpha>.05,76+alpha*177,pixels).astype('u1')
 patches=[]
 assert len(data['copies'])==26
 for name,off,p in data['copies']:
  old=g.read(3,p,3840)
  assert hashlib.sha256(old).hexdigest()==data['sha256']
  a=np.frombuffer(old,'u1').reshape(30,128).copy()
  a[:,:80]=pixels
  if name in packed:
   buf,base=packed[name]
   assert buf[base+off:base+off+3840]==old
   buf[base+off:base+off+3840]=a.tobytes()
  else:patches.append((3,p,a.tobytes()))
  if write:
   pal=np.frombuffer(g.read(3,p+3840+96,1024),'u1').reshape(256,4)
   ids=a.astype(int)
   rgb=pal[(ids&~24)+(ids&8)*2+(ids&16)//2,:3]
   Image.fromarray(rgb).save(f'work/ui/button-{name}.png')
 return patches

if __name__=='__main__':controller({},True)
