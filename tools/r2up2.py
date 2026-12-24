# アプリから外す大きな音声をR2へ：ミュージック（bgm/mN.mp4）・羊の声5つ（sheepX/cNN.m4a）・朗読と瞑想（vc_storyNN.m4a, vc_mediNN.m4a）
import boto3,os,sys,re,json,concurrent.futures as cf
env=dict(l.strip().split('=',1) for l in open('/root/.r2tmp.env') if '=' in l)
c=boto3.client('s3',endpoint_url=env['EP'],aws_access_key_id=env['AK'],aws_secret_access_key=env['SK'],region_name='auto')
B='neochi-sounds';S='/home/claude/neochi-app/www/snd'
jobs=[]
for f in sorted(os.listdir(S)):
    if re.fullmatch(r'm\d+\.mp4',f):jobs.append((f'{S}/{f}','bgm/'+f))
for v in 'LCKGP':
    for f in sorted(os.listdir(f'{S}/sheep{v}')):jobs.append((f'{S}/sheep{v}/{f}',f'sheep{v}/{f}'))
for f in sorted(os.listdir(f'{S}/vc')):
    if re.fullmatch(r'(story|medi)\d+\.m4a',f):jobs.append((f'{S}/vc/{f}','vc_'+f))
print(len(jobs),'files',round(sum(os.path.getsize(a) for a,_ in jobs)/1e6,1),'MB')
if len(sys.argv)>1 and sys.argv[1]=='dry':
    for a,k in jobs[:3]+jobs[-8:]:print(k)
    sys.exit()
def up(j):
    a,k=j
    for t in range(3):
        try:
            c.upload_file(a,B,k,ExtraArgs={'ContentType':'audio/mp4','CacheControl':'public, max-age=31536000'})
            n=c.head_object(Bucket=B,Key=k)['ContentLength'];assert n==os.path.getsize(a);return k,n
        except Exception as e:err=str(e)[:80]
    return k,'NG '+err
with cf.ThreadPoolExecutor(8) as ex:r=list(ex.map(up,jobs))
bad=[x for x in r if not isinstance(x[1],int)];print(len(r),'uploaded, ng',bad)
json.dump(dict(r),open('/home/claude/work/app28/r2_sizes.json','w'))
