import zipfile,collections,io,os
size=22897368334
class Tail:
 def __init__(self,data):
  self.data=data
  self.o=size-len(data)
  self.pos=0
 def seek(self,offset,whence=0):
  self.pos=[0,self.pos,size][whence]+offset
  return self.pos
 def tell(self):return self.pos
 def read(self,n=-1):
  st=self.pos-self.o
  if st<0: raise ValueError(st)
  dat=self.data[st:] if n<0 else self.data[st:st+n]
  self.pos+=len(dat)
  return dat
 def seekable(self):return True
archive=zipfile.ZipFile(Tail(open('z1','rb').read()))
a=archive.infolist()
if __name__=='__main__':
 print(len(a),collections.Counter(f.filename.rsplit('.',1)[-1] for f in a if '.' in f.filename).most_common(14))
 for f in [s for s in a if ('.' in s.filename and s.filename.split('.')[-1].lower() in ['csv','txt','xlsx','json','md','pdf'])][:16]: print(f.header_offset,f.compress_size,f.filename)
 open('index','w').writelines(f'{f.header_offset} {f.compress_size} {f.filename}\n' for f in a)
