from build import *
import av,numpy as np,io
from PIL import ImageDraw
def demux():
 k=iso.get_record(iso_path='/MOVIE/SC2_MOV.PSS;1')
 raw=read(-2,k.extent_location()*2048,k.data_length)
 video=bytearray()
 audio=bytearray()
 p=0
 while p<len(raw):
  assert raw[p:p+3]==b'\0\0\1',p
  t=raw[p+3]
  if t==0xb9:break
  if t==0xba:
   p+=14+(raw[p+13]&7)
   continue
  end=p+6+int.from_bytes(raw[p+4:p+6],'big')
  if t==0xe0:video.extend(raw[p+9+raw[p+8]:end])
  if t==0xbd:audio.extend(raw[p+13+raw[p+8]:end])
  p=end
 print('PSS',p,len(raw),'video',len(video),'headers',video.count(b'\0\0\1\xb3'),'audio',len(audio),audio[:40])
 return video,audio
def inspect():
 video,audio=demux()
 data=audio[40:40+wordlen(audio)]
 print('seconds',len(data)/192000)
 if '--vad' in sys.argv:
  from faster_whisper.vad import get_speech_timestamps
  assert np.frombuffer(audio[8:24],dtype='<u4').tolist()==[1,48000,2,512]
  left,right=np.frombuffer(data,dtype='<i2').reshape(-1,2,256).astype('f4').transpose(1,0,2)
  report={}
  for name,channel in [('mid',(left+right)/2),('side',left-right),('left',left),('right',right)]:
   x=channel.ravel()
   samples=x[:len(x)//3*3].reshape(-1,3).mean(1)/32768
   spans=get_speech_timestamps(samples,threshold=.3,min_speech_duration_ms=200,speech_pad_ms=80)
   report[name]=[[round(r[key]/16000,3) for key in ('start','end')] for r in spans]
  print('Speech candidates (seconds)',report)
 if '--write' not in sys.argv:return
 out=root/'source'
 frames=[]
 with av.open(io.BytesIO(video),format='mpegvideo') as media:
  print(media.streams.video[0].average_rate)
  for n,frame in enumerate(media.decode(video=0)):
   if n%300==0:frames.append(frame.to_image().resize((160,120)))
 print('frames',n+1)
 sheet=Image.new('RGB',(960,120*((len(frames)+5)//6)))
 for i,im in enumerate(frames):sheet.paste(im,((i%6)*160,(i//6)*120))
 sheet.save(out/'movie.jpg')
 if '--speech' in sys.argv:
  from faster_whisper import WhisperModel
  samples=np.frombuffer(data,dtype='<i2').reshape(-1,2,256).mean(1).ravel()
  samples=(samples[:len(samples)//3*3].reshape(-1,3).mean(1)/32768).astype('f4')
  model=WhisperModel('small',device='cpu',compute_type='int8',local_files_only=True,cpu_threads=3)
  cues,_=model.transcribe(samples,language='ja',beam_size=2,condition_on_previous_text=False)
  with (out/'speech.jsonl').open('w',encoding='utf8') as f:
   for c in cues:
    print(json.dumps([c.start,c.end,c.text],ensure_ascii=False),file=f,flush=True)
def wordlen(b):return int.from_bytes(b[36:40],'little')
if __name__=='__main__':inspect()
