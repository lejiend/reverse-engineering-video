# python3 check.py film.mp4 : length, loudness, peak, black or frozen stretches, joins, and design-comparison.jpg (reference above, ours below)
import subprocess as sp,sys,re,os
from concurrent.futures import ThreadPoolExecutor as TP
from PIL import Image
f=sys.argv[1];R=lambda a:sp.run(a,capture_output=True,text=True)
def probe():return R(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_read_packets,duration,color_space','-of','compact',f]).stdout.strip()
def loud():
    e=R(['ffmpeg','-hide_banner','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-']).stderr[-900:];return 'loudness '+re.findall(r'I:\s+(\S+)',e)[-1]+' LUFS, true peak '+re.findall(r'Peak:\s+(\S+)',e)[-1]+' dBFS'
def still():
    e=R(['ffmpeg','-hide_banner','-hwaccel','videotoolbox','-i',f,'-an','-vf','scale=480:-2,blackdetect=d=0.1:pix_th=0.03,freezedetect=n=0.0004:d=0.35','-f','null','-']).stderr;return 'black: '+str(re.findall(r'black_start:(\S+) black_end:(\S+)',e))+'\nfrozen: '+str(re.findall(r'freeze_(?:start|end): (\S+)',e))
T=[.9,1.8,3.3,5.2,8,11.6,12.6,13.1,13.7,14.3,14.9,15.55,16,16.6,17.3,17.9,18.7,19.6,20.6,21.1,21.8,22.8,23.45,23.7,24.5,25.2,25.8,26.7,27.5,27.9,28.15]
os.makedirs('work/cmp',exist_ok=True)
def grab(a):
    v,n,t=a;sp.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',v,'-frames:v','1','-vf','scale=384:-2',f'work/cmp/{n}{t}.png'])
if "calm" in sys.argv:   # the calm cut has its own order: only the technical checks
    [print(x()) for x in(probe,loud,still)];sys.exit()
with TP(6) as p:
    r=[p.submit(x) for x in(probe,loud,still)];list(p.map(grab,[(v,n,t) for t in T for v,n in(('../source/video.mp4','a'),(f,'b'))]));[print(x.result()) for x in r]
C=8;rows=-(-len(T)//C);S=Image.new('RGB',(384*C,(432+14)*rows),'#fff')
for i,t in enumerate(T):
    for k,n in enumerate('ab'):S.paste(Image.open(f'work/cmp/{n}{t}.png'),(i%C*384,i//C*446+k*216))
S.save('design-comparison.jpg',quality=88)
