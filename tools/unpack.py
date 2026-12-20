import sys,json,os,struct
f,out=sys.argv[1],sys.argv[2];os.makedirs(out,exist_ok=True)
b=open(f,'rb').read();n=struct.unpack('<I',b[:4])[0]
try: h=json.loads(b[4:4+n])
except Exception:
    n=struct.unpack('>I',b[:4])[0];h=json.loads(b[4:4+n])
p=4+n
for name,l in h:
    open(os.path.join(out,os.path.basename(name)),'wb').write(b[p:p+l]);p+=l
print(f,len(h),[x[0] for x in h])
