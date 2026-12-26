"""Generate matching Blockbench projects and Java item assets from cuboids."""
import base64,json,math,shutil,struct,uuid,zlib
from pathlib import Path

def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf8')

def atlas():
    colors='391d1a 612f21 92512d be783e 91602e dca440 ffe391 12332e 185043 27705a e5c79a fff1cd 251a21 a22d28 1ca7ae 772834'.split()
    pixels=bytearray()
    for y in range(256):
        pixels.append(0)
        for x in range(256):
            i=x//64+4*(y//64)
            grain=math.sin(x*34.24+y*90.55)*math.cos(x*21.03-y*7.02)
            v=grain*7
            if i<4:v+=10*math.sin(1.5*y+math.sin(x*.14+y*.22))+5*math.sin(y*.35)
            elif i in [4,5,6]:v+=11*math.sin((x+y)*.16)
            elif i in [7,8,9]:v+=4*((x+y)%2)
            pixels.extend(max(0,min(255,int(a+v))) for a in bytes.fromhex(colors[i]))
    def part(k,v):return struct.pack('>I',len(v))+k+v+struct.pack('>I',zlib.crc32(k+v))
    return b'\x89PNG\r\n\x1a\n'+part(b'IHDR',struct.pack('>IIBBBBB',256,256,8,2,0,0,0))+part(b'IDAT',zlib.compress(pixels,9))+part(b'IEND',b'')

def create(out):
    rp=Path('build/antler-rp')
    src=Path('build/antler-source')
    assets=rp/'assets/tavern'
    for folder in (rp,src):
        if folder.exists():shutil.rmtree(folder)
        folder.mkdir()
    for folder in ['textures/item','models/item','items']:(assets/folder).mkdir(parents=True)
    save(rp/'pack.mcmeta',dict(pack=dict(min_format=[88,0],max_format=[88,0],description='鹿角骰馆 · 黄铜与象牙 | 26.2')))
    png=atlas()
    (assets/'textures/item/antler.png').write_bytes(png)
    (src/'antler.png').write_bytes(png)
    tex=dict(name='antler.png',id='0',folder='item',namespace='tavern',width=256,height=256,uv_width=16,uv_height=16,
             internal=True,uuid=str(uuid.uuid4()),source='data:image/png;base64,'+base64.b64encode(png).decode())
    parts=[]
    def cube(name,x,y,z,w,h,d,col):
        u,v=col%4*4,col//4*4
        faces={side:dict(texture='#0',uv=[u+.25,v+.25,u+3.75,v+3.75]) for side in ['up','down','west','east','north','south']}
        p={'name':name,'faces':faces}
        for sign,k in [(-1,'from'),(1,'to')]:
            p[k]=[round(8+a+sign*b/2,5) for a,b in zip([x,y,z],[w,h,d])]
            assert all(-16<=a<=32 for a in p[k])
        parts.append(p)
    def export(key):
        save(assets/f'items/{key}.json',dict(model=dict(type='minecraft:model',model='tavern:item/'+key)))
        save(assets/f'models/item/{key}.json',dict(format_version='26.2',textures={'0':'tavern:item/antler','particle':'#0'},elements=parts))
        elements=[]
        for e in parts:
            faces={k:dict(v,texture=0) for k,v in e['faces'].items()}
            elements.append(dict(e,type='cube',box_uv=False,origin=[8]*3,uuid=str(uuid.uuid4()),autouv=0,faces=faces))
        save(src/(key+'.bbmodel'),dict(meta=dict(format_version='5.0',model_format='java_block',box_uv=False),name=key,
              java_block_version='26.2',resolution=dict(width=16,height=16),elements=elements,groups=[],
              outliner=[e['uuid'] for e in elements],textures=[tex]))
        parts.clear()
    # Table: ten model units per world block. Coordinates use the floor as zero.
    cube('胡桃木桌身',0,7.55,0,9.96,.9,9.96,1)
    cube('深色束腰',0,6.85,0,9.4,.5,9.4,0)
    cube('黄铜细边',0,7.54,0,10,.1,10,5)
    cube('松绿绒毡',0,8.2,0,9.36,.4,9.36,8)
    for sign in [-1,1]:
        cube('长边',0,8.22,sign*4.84,9.36,.44,.32,2)
        cube('扶手',sign*4.84,8.24,0,.32,.48,10,2)
        cube('金丝',sign*4.79,8.49,0,.05,.02,9.2,5)
        cube('金线',0,8.414,sign*3.22,8.92,.024,.04,4)
        for i,b in enumerate([9,4,15]):
            x=(i-1)*2.68*sign
            cube('牌座',x,8.46,4.014*sign,2.54,.12,1.17,0)
            cube('铜边',x,8.55,4.014*sign,2.46,.06,1.1,5)
            cube('珐琅',x,8.61,4.014*sign,2.34,.06,.99,b)
        for end in [-1,1]:
            x,z=sign*3.77,end*3.77
            for y,w,h,b in [(0,1.48,.46,0),(.46,1.39,.2,5),(.66,1.08,4.72,1),(5.38,1.28,.38,3),(5.76,1.38,.16,5),(5.92,1.5,.68,1)]:
                cube('车木桌腿',x,y+h/2,z,w,h,w,b)
            cube('包角',sign*4.8,8.33,end*4.8,.4,.52,.4,5)
            cube('铆钉',sign*4.8,8.63,end*4.8,.14,.08,.14,6)
        for i in range(-3,4):cube('铜钉',i*1.34,7.28,sign*4.98,.09,.09,.04,5)
    export('table')
    for key,b in [('blue',9),('red',15)]:
        cube('座板',0,5,0,10,1.2,8,1)
        cube('包边',0,5.75,0,10.05,.3,8.06,5)
        cube('软垫',0,6.22,0,9.7,.7,7.84,b)
        cube('靠背',0,10.2,3.78,8.9,8.56,.8,2)
        cube('皮革',0,10.2,3.78,7.82,7.64,.96,b)
        for side in [-1,1]:
            for end in [-1,1]:cube('椅腿',side*4.25,2.2,end*3.18,1.22,4.4,1.22,1)
            cube('立柱',side*4.45,10.43,3.64,1.1,9.7,1.23,1)
            cube('柱帽',side*4.45,15.45,3.64,1.24,.56,1.32,5)
            for n in range(5):
                cube('鹿角',side*(.25+.62*n),10.25+.5*n,4.34,.73,.64,.23,5)
                if n%2:cube('角枝',side*(.25+.62*n),10.97+.5*n,4.34,.29,.86,.2,6)
        export('chair_'+key)
    for y,w,h,b in [(-6,9,1.2,0),(-5,9.6,.8,5),(-4.45,9.28,.36,6)]:
        cube('骰盅底',0,y,0,w,h,w,b)
    for y,w,h,b in [(-3.24,9.6,2.08,1),(-1,10.2,2.4,2),(.56,10.5,.72,4),(2.13,10.7,2.42,1),(4.29,11.2,1.9,2),(5.48,11.6,.54,5),(5.89,11.69,.28,6)]:
        for sign in [-1,1]:
            cube('皮革',sign*(w-.84)/2,y,0,.84,h,w,b)
            cube('皮革',0,y,sign*(w-.84)/2,w-1.68,h,.84,b)
    for sign in [-1,1]:
        for x in [-3,0,3]:cube('铆钉',x,.58,sign*5.31,.43,.44,.18,6)
    export('cup')
    # Six inset panels with chamfered corners and contrasting pip rims.
    cube('骨芯',0,0,0,14.8,14.8,14.8,10)
    for n,(k,sign) in enumerate([(1,1),(2,1),(0,1),(0,-1),(2,-1),(1,-1)],1):
        def panel(name,x,y,z,w,h,d,b):
            p=[x,y];p.insert(k,z*sign)
            size=[w,h];size.insert(k,d)
            cube(name,*p,*size,b)
        panel('象牙面',0,0,7.62,13.96,13.96,.56,11)
        points=[(0,0)] if n%2 else []
        if n>=2:points+=[(-1,-1),(1,1)]
        if n>=4:points+=[(-1,1),(1,-1)]
        if n==6:points+=[(-1,0),(1,0)]
        for x,y in points:
            r=1.37 if n==1 else 1
            for w,h,z,b in [(3,2.12,7.915,4),(2.12,3,7.925,4),(2.53,1.68,7.96,13 if n==1 else 12),(1.68,2.53,7.975,13 if n==1 else 12)]:
                panel('点数 '+str(n),x*4.05,y*4.05,z,w*r,h*r,.045,b)
    export('die')
    for key,color in [('rest',7),('picked',5),('held',14)]:
        cube('底托',0,0,0,15.8,1.1,15.8,0)
        cube('镶边',0,.76,0,15.5,.46,15.5,color)
        cube('皮垫',0,1,0,13.95,.18,13.95,7)
        export(key)
    for w,h,z,b in [(14,7,0,4),(11,11,.05,5),(7,14,.1,5),(9,9,1.06,6),(2,6,1.33,4),(5,2,1.35,4)]:
        cube('金币',0,0,z,w,h,1.86 if z<1 else .36,b)
    export('coin')
    # The display case is viewed from both ends of the table.
    for y,w,h,d,b in [(-1.2,39.5,1,6,0),(-.56,40,.28,6.35,5),(-.06,39.8,.72,6.2,1),(.36,39.3,.12,5.8,7)]:
        cube('悬架',0,y,0,w,h,d,b)
    for x in [-16,-8,0,8,16]:
        cube('铜托',x,.51,0,6.75,.18,5,4)
        cube('绒垫',x,.66,0,6.42,.14,4.7,9)
        for side in [-1,1]:cube('铆钉',x,-.03,side*3.13,.37,.39,.14,6)
    export('reliquary')
    for side in [-1,1]:
        cube('冠箍',0,-3.1,side*4.5,13,3,1.2,5)
        cube('金沿',0,-4.62,side*4.5,13.5,.57,1.45,6)
        cube('侧箍',side*5.89,-3.1,0,1.2,3,7.8,4)
        for x,h in [(-5.5,4),(-2.8,2),(0,5.65),(2.8,2),(5.5,4)]:
            cube('金叶',x,-1.6+h/2,side*4.5,1.72,h,1.1,5)
            cube('珠顶',x,h-1,side*4.5,1.28,1.34,1.28,6)
        cube('宝石座',0,-1,side*5.21,3.26,3.86,.58,4)
        cube('石榴石',0,-1,side*5.67,2.28,2.85,.46,13)
        cube('高光',-.54,-.14,side*5.95,.55,.54,.12,11)
    export('crown')
    for side in [-1,1]:
        cube('链环',side*1.1,5.78,0,.65,2.64,1,5)
        for i in range(5):
            for vert in [-1,1]:
                cube('菱形金框',side*(5.4-i*1.08),vert*i*1.08-.74,0,1.47,1.5,2.35,5 if i<4 else 6)
    cube('顶环',0,7,0,2.4,.57,1,6)
    cube('坠尖',0,-6.2,0,1.5,1.62,2.1,6)
    for i,w in enumerate([1.75,3.84,6.17,8.55,6.17,3.84,1.75]):
        cube('绿松石',0,i-3.74,0,w,1,3.9-abs(3-i)*.59,14 if i<5 else 9)
    for side in [-1,1]:
        cube('星芒',0,-.72,side*2.02,1.26,3.5,.28,11)
        cube('星芒',0,-.72,side*2.21,3.5,1.14,.17,11)
    export('charm')
    for y,w,h,d,b in [(-5.3,8,1.4,6,1),(-3.43,11,2.34,8,2),(-.68,12,3.16,9,3),(1.89,9,1.98,7,2),(3.35,6,1,5.6,6),(4.62,7,1.54,5,1),(5.98,9,1.18,6,2)]:
        cube('鹿皮钱袋',0,y,0,w,h,d,b)
    for side in [-1,1]:
        cube('绳结',2.65,3.11,side*3.46,1.44,1.56,1.1,5)
        cube('钱币',0,-1,side*4.58,4.44,4.46,.66,5)
        cube('方孔',0,-1,side*4.95,1.65,1.65,.18,1)
    export('purse')
    for x,y,w,h,d,b in [(-1.7,5.5,6.4,2.1,5,1),(-1.7,4,7.4,1.1,5.6,5),(-1.65,2.1,6.5,2.7,5,10),(-1.12,-.42,5.4,2.34,4.5,11),(-.1,-2.55,4.32,1.92,3.57,11),(1.32,-4.33,3.53,1.64,2.73,11),(3.26,-5.78,2.56,1.26,1.92,10),(5.14,-6.58,1.64,.8,1.24,11)]:
        cube('弯牙',x,y,0,w,h,d,b)
    for side in [-1,1]:
        cube('红绳',-1.7,5.58,side*2.51,5.86,1,.47,13)
        cube('金扣',-1.7,4.76,side*2.84,1.68,2,.64,6)
    export('fang')
    for y,w,h,b in [(-5.82,2.8,2.31,4),(-4.06,13,1.21,6),(-2.89,11.5,1.13,4),(-1.74,10,1.17,5),(.69,8.8,3.69,5),(3.08,7.34,1.1,6),(4.15,4.36,1.04,4),(5.47,2.5,1.6,5)]:
        cube('铜铃',0,y,0,w,h,w*.78,b)
    for side in [-1,1]:
        cube('红绸',side*2.81,5.94,0,3.41,1.72,1.67,13)
        cube('绳结',0,5.89,side*1.03,2.38,2.6,.82,15)
        cube('铃纹',0,.75,side*3.5,6.5,.55,.23,4)
        cube('铜钉',0,.75,side*3.82,1.32,1.43,.55,6)
    export('bell')
    cube('背包底托',0,-6.28,0,13,1.16,8,0)
    cube('黄铜滚边',0,-5.52,0,13.11,.48,8.1,5)
    cube('鞍皮包身',0,-.45,0,11.5,9.72,6.74,2)
    cube('包盖',0,3.62,0,12.1,2.38,7.4,3)
    cube('提手',0,6.56,0,5.5,.93,1.43,1)
    for side in [-1,1]:
        cube('提手根',side*2.3,5.49,0,.95,1.65,1.4,1)
        cube('侧袋',side*6.35,-1.68,0,1.28,5.87,5.8,1)
        cube('小袋',0,-2.53,side*3.83,7.03,4.46,1.1,3)
        cube('包扣',0,.87,side*4.05,2.33,3.65,.65,1)
        cube('铜锁',0,.11,side*4.55,1.71,1.54,.43,6)
        for k in [-1,1]:
            cube('皮带',k*4.45,-.17,side*3.86,1.16,9.44,.42,0)
            cube('带扣',k*4.45,1.3,side*4.16,1.44,1.06,.32,5)
    export('backpack')
    from relics import make_models
    make_models(cube,export)
    shutil.make_archive(str(out/'Antler-26.2-Resources'),'zip',rp)
    shutil.make_archive(str(out/'Antler-Blockbench'),'zip',src)
