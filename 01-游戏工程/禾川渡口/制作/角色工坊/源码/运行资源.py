"""就地读取本机两端的游戏数据，确认使用的是当前人物与手势。只读。"""
from pathlib import Path
import struct,io,sys
root=Path(__file__).resolve().parents[3]
def decode(block,n,codec):
    if codec==0:return block
    if codec==1:
        import lzma
        p=block[0];size=int.from_bytes(block[1:5],'little')
        fmt={'id':lzma.FILTER_LZMA1,'dict_size':size,'lc':p%9,'lp':(p//9)%5,'pb':p//45}
        result=lzma.LZMADecompressor(format=lzma.FORMAT_RAW,filters=[fmt]).decompress(block[5:],max_length=n)
        assert len(result)==n
        return result
    if codec not in (2,3):raise ValueError(codec)
    result=bytearray()
    pos=0
    def length(n):
        nonlocal pos
        if n==15:
            while True:
                b=block[pos];pos+=1;n+=b
                if b!=255:break
        return n
    while pos<len(block):
        b=block[pos];pos+=1
        count=length(b>>4)
        result+=block[pos:pos+count];pos+=count
        if pos>=len(block):break
        dist=block[pos]+(block[pos+1]<<8);pos+=2
        count=length(b&15)+4
        if dist>=count:
            ofs=len(result)-dist;result+=result[ofs:ofs+count]
        else:
            assert dist
            result+=(result[-dist:]*(1+count//dist))[:count]
    assert len(result)==n
    return result
def web(path):
    f=path.open('rb')
    if f.read(16)!=b'UnityWebData1.0\0':raise ValueError('网页数据格式不符')
    end=struct.unpack('<I',f.read(4))[0]
    while f.tell()<end:
        at,n,k=struct.unpack('<III',f.read(12))
        if f.read(k)==b'data.unity3d':break
    f.seek(at)
    def label():
        while f.read(1) not in (b'\0',b''):pass
    label();version=struct.unpack('>I',f.read(4))[0];label();label()
    total,b,z,flags=struct.unpack('>QIII',f.read(20))
    f.seek(at+((f.tell()-at+15)//16)*16)
    table=io.BytesIO(decode(f.read(b),z,flags&63));table.read(16)
    count=struct.unpack('>I',table.read(4))[0]
    if flags&512:f.seek(at+((f.tell()-at+15)//16)*16)
    out=bytearray();base=f.tell()
    for j in range(count):
        raw,compressed,fmt=struct.unpack('>IIH',table.read(10))
        if version>=9:f.seek(base+struct.unpack('>Q',table.read(8))[0])
        out+=decode(f.read(compressed),raw,fmt&63)
    f.close()
    return out
def check(cast_only=False):
    game=root/'运行版本';ok=True
    for title,path in [('本机',game/'Hechuan.app/Contents/Resources/Data/resources.assets'),('网页',game/'Web/Build/Web.data')]:
        data=web(path) if title=='网页' else path.read_bytes()
        for id,name in [('Travelers','人物'),('Grip','手势'),('Hechuan','渡口'),('Boat','渡船'),('Props','道具'),('Wheel','水碓'),('Ridge','山岭')]:
            if cast_only and id in ('Ridge','Wheel'):continue
            x=(root/'Hechuan/Assets/Resources/Scape'/(id+'.bytes')).read_bytes()
            good=data.find(x)>=0
            ok=ok and good
            print(title,name,'已更新' if good else '与工程不同',flush=True)
        del data
    return ok
if __name__=='__main__':
    focus='--人物' in sys.argv
    if focus:print('人物相关资源逐字节核对。山岭及水碓由场景工程单独维护。')
    sys.exit(0 if check(focus) else 1)
