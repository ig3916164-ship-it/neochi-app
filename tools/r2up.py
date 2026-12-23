import boto3,os,sys,concurrent.futures as cf
env=dict(l.strip().split('=',1) for l in open('/root/.r2tmp.env') if '=' in l)
c=boto3.client('s3',endpoint_url=env['EP'],aws_access_key_id=env['AK'],aws_secret_access_key=env['SK'],region_name='auto')
B='neochi-sounds'
if sys.argv[1]=='head':
  for k in sys.argv[2:]:
    try:print(k,c.head_object(Bucket=B,Key=k)['ContentLength'])
    except Exception as e:print(k,'NG',str(e)[:80])
  sys.exit()
d=sys.argv[2];fs=sorted(os.listdir(d))
def up(f):
  for t in range(3):
    try:
      c.upload_file(os.path.join(d,f),B,f,ExtraArgs={'ContentType':'audio/flac','CacheControl':'public, max-age=31536000'});
      n=c.head_object(Bucket=B,Key=f)['ContentLength'];assert n==os.path.getsize(os.path.join(d,f));return f,'ok'
    except Exception as e:err=str(e)[:80]
  return f,'NG '+err
with cf.ThreadPoolExecutor(6) as ex:
  r=list(ex.map(up,fs))
bad=[x for x in r if x[1]!='ok'];print(len(r),'ng',bad)
