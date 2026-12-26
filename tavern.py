from pathlib import Path
import json,shutil,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import antler_models
from relics import ITEMS
root=Path('build/tavern')
out=Path('成品/鹿角骰馆')
out.mkdir(parents=True,exist_ok=True)
antler_models.create(out)
if root.exists():shutil.rmtree(root)
def write(p,v):
    p=root/p
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(v+'\n',encoding='utf8')
def j(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def fn(n,*lines):write('data/tavern/function/'+n+'.mcfunction','\n'.join(lines))
def f(n):return 'function tavern:'+n
def s(k,v):return f'scoreboard players set #{k} antler {v}'
def a(k,v):return f'scoreboard players {"add" if v>=0 else "remove"} #{k} antler {abs(v)}'
def op(k,l,o='='):return f'scoreboard players operation #{k} antler {o} #{l} antler'
def c(t,r):
    return 'execute '+' '.join(('unless' if p.startswith('!') else 'if')+' score #'+p.strip('!').replace(':',' antler matches ') for p in t.split())+' run '+r
def go(t,n):return c(t,'return run '+f(n))
def xyz(*p):return ' '.join('~'+str(round(i,4)) for i in p)
def ent(kind,p,t,nbt):
    tags=['at.all','at.new']+['at.'+v for v in t.split()]
    return f'summon {kind} {xyz(*p)} {{Tags:{j(tags)},{nbt}}}'
def tr(*p):return 'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:['+','.join(str(i)+'f' for i in p)+']}'
def axis(k,degrees):
    t=math.radians(degrees)/2
    return tuple(math.sin(t) if i==k else 0 for i in range(3))+(math.cos(t),)
def mul(p,q):
    x,y,z,w=p
    a,b,c,d=q
    return (w*a+x*d+y*c-z*b,w*b-x*c+y*d+z*a,w*c+x*b-y*a+z*d,w*d-x*a-y*b-z*c)
up=[axis(0,0),axis(0,-90),axis(2,90),axis(2,-90),axis(0,90),axis(0,180)]
def trans(scale,q,offset):
    def floats(v):return '['+','.join(f'{x:.6f}f' for x in v)+']'
    return 'transformation:{scale:'+floats([scale]*3)+',translation:'+floats(offset)+',left_rotation:'+floats(q)+',right_rotation:[0f,1f,0f,0f]}'
def model(key,x,y,z,scale,tag,q=up[0]):
    return ent('item_display',(x,y,z),tag,'item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"tavern:'+key+'"}},item_display:"none",brightness:{block:15,sky:15},'+trans(scale,q,(0,0,0)))
def target(tag):return '@e[tag=at.'+tag+',distance=..5,limit=1]'
DIE=.068
def move(tag,q,y,z=0,x=0,t=2,scale=DIE):
    return 'data merge entity '+target(tag)+' {start_interpolation:0,interpolation_duration:'+str(t)+','+trans(scale,q,(x,y,z))+'}'
def label(x,y,z,v,text,t,flat=False):
    return ent('text_display',(x,y,z),t,'text:'+j(text)+',background:0,shadow:1b,line_width:500,brightness:{block:15,sky:15},Rotation:[0f,'+('-90f' if flat else '0f')+'],'+tr(v,v,v))
def hit(x,y,z,w,h,i):return ent('interaction',(x,y,z),'hit k'+str(i),f'width:{w}f,height:{h}f,response:1b')
def show(t,*parts):return 'execute as @e[tag=at.'+t+',distance=..4] run data modify entity @s text set value '+j(['',*parts])
def num(k):return dict(score=dict(name='#'+k,objective='antler'))
def msg(*p):return show('msg',*p)
D=range(1,7)
write('pack.mcmeta',j(dict(pack=dict(min_format=[107,1],max_format=[107,1],description='鹿角骰馆 · 六骰博弈 | Java 26.2'))))
for k in ['tick','load']:write('data/minecraft/tags/function/'+k+'.json',j(dict(values=['tavern:'+k])))
fn('load','scoreboard objectives add antler dummy',a('epoch',0),a('game',0))
fn('stamp','scoreboard players operation @e[tag=at.new,distance=..5] antler = #epoch antler','tag @e[tag=at.new,distance=..5] remove at.new')
fn('remove',a('epoch',1),'execute in minecraft:overworld run kill @e[tag=at.all]',s('phase',0))
fn('create','execute unless dimension minecraft:overworld run return fail',
   'execute align xz positioned ~0.5 ~ ~-1.5 run '+f('build'))
table=[f('remove'),ent('marker',(0,0,0),'root','data:{}'),
       model('table',0,0,0,1.6,'table')]
def tp(tag,x,y,z,rot=''):return 'tp '+target(tag)+' '+xyz(x,y,z)+rot
for p,side in [(1,1),(2,-1)]:
    yaw=180 if side==1 else 0
    def plate(x,z,text,tag,size,y=.854):
        return label(x*side,y,z*side,size,text,f'{tag} {tag}_{p}',True).replace('Rotation:[0f,',f'Rotation:[{180-yaw}f,')
    def scoreline(y,tag,size):
        return label(0,y,-.476*side,size,'',f'{tag} {tag}_{p}').replace('Rotation:[0f,0f]',f'Rotation:[{180-yaw}f,-28f]')
    table.extend([model('chair_'+('blue' if p==1 else 'red'),0,0,1.01*side,1.6,f'chair{p}',axis(1,180-yaw)),
                  ent('armor_stand',(0,.655,1.01*side),f'seat{p} seat',f'Invisible:1b,Marker:1b,Invulnerable:1b,NoGravity:1b,Rotation:[{yaw}f,0f]'),
                  hit(0,.12,1.01*side,.9,.59,11+p),
                  *[hit(x,.71,1.382*side,.246,.803,11+p) for x in [-.369,-.123,.123,.369]],
                  scoreline(1.208,'scores',.291),scoreline(1.117,'pot',.245),scoreline(1.026,'msg',.231),
                  model('cup',.396*side,.917,.246*side,.184,f'cup{p} cup').replace('item_display:"none"','item_display:"none",teleport_duration:4'),
                  hit(.396*side,.841,.246*side,.14,.158,9+p),
                  model('backpack',.532*side,.93,.428*side,.182,f'bag{p}'),
                  plate(.532,.553,'§e背包','bagname',.199,.881),
                  hit(.532*side,.841,.44*side,.178,.182,43+p)])
    for i,x in enumerate([-.268,0,.268],7):
        table.extend([plate(x,.432,'','b'+str(i),.206,.867),hit(x*side,.853,.432*side,.199,.032,i).replace('"at.hit"',f'"at.hit","at.edge{p}"')])
    fn(f'sit{p}',f'execute if entity @s[type=player] run tp @s ~ ~.66 ~{1.01*side} {yaw} 46',
       f'ride @s mount '+target(f'seat{p}'))
    fn(f'park{p}',tp(f'cup{p}',.396*side,.917,.246*side),tp('k'+str(9+p),.396*side,.841,.246*side),move(f'cup{p}',up[0],0,scale=.184))
    fn(f'lift{p}',tp(f'cup{p}',0,1.139,.22*side),tp('k'+str(9+p),0,1.044,.22*side),move(f'cup{p}',axis(0,-side*17),0,scale=.184))
idle=[(-.197,.053),(-.142,-.126),(-.041,.101),(.012,-.057),(.129,.082),(.191,-.105)]
reset=[]
for i in D:
    x,z=idle[i-1]
    table.extend([hit(x,.841,z,.099,.092,i),model('die',x,.875,z,DIE,f'die die{i}',up[i-1]).replace('item_display:"none"','item_display:"none",teleport_duration:8'),
                  model('rest',x,.844,z,.084,f'tray{i} tray')])
    reset.extend([tp('k'+str(i),x,.841,z),tp('die'+str(i),x,.875,z,f' {i*37} 0'),tp('tray'+str(i),x,.844,z,f' {i*37} 0')])
fn('build',*table,f('stamp'),f('lobby'))
fn('lobby','execute as @e[tag=at.seat,distance=..4] on passengers run ride @s dismount',a('game',1),'kill @e[tag=at.coin,distance=..5]',*[s(k,0) for k in 'phase ai p1 p2 turn pot val timer taken coins'.split()],
   f('park1'),f('park2'),*reset,
   *[s(k+str(i),v) for i in D for k,v in [('d',i),('lock',0),('pick',0)]],
   *[s(k,0) for k in ['host','mode','bot','away','cpu','retry','notice']],f('setup/reset1'),f('setup/reset2'),f('setup/render'),f('draw'))
fn('display',show('scores','§b青方  ',num('p1'),'     §6◆     §c赤方  ',num('p2')),
   show('pot','§f本轮  ',num('pot'),'    §e已选  ',num('val'),'    §7目标  4000'))
# Each throw uses one outcome per moving die. The item stays alive during interpolation.
frames=[]
def tray(i,key):
    return 'data modify entity '+target('tray'+str(i))+' item.components."minecraft:item_model" set value "tavern:'+key+'"'
for n,face in enumerate(up,1):
    normal=[(0,1,0),(0,0,1),(1,0,0),(-1,0,0),(0,0,-1),(0,-1,0)][n-1]
    assert abs(mul(mul(face,normal+(0,)),tuple(-v for v in face[:3])+(face[3],))[1]-1)<1e-6
for i in D:
    tag=f'die{i}'
    fn('die/'+str(i),c(f'pick{i}:0 lock{i}:0',tray(i,'rest')),c(f'pick{i}:1',tray(i,'picked')),c(f'lock{i}:1',tray(i,'held')),
       *[c(f'pick{i}:{pick} lock{i}:{lock}',move(f'tray{i}',up[0],0,scale=.084 if pick or lock else 0)) for pick,lock in [(0,0),(1,0),(0,1)]],
       *[c(f'd{i}:{n} pick{i}:{pick} lock{i}:{lock}',move(tag,face,.022*pick+.01*lock,t=3)) for n,face in enumerate(up,1) for pick,lock in [(0,0),(1,0),(0,1)]])
    delay=[1,3,0,2,1,3][i-1]
    direction=(-1)**i
    for k,(height,spin,twist) in enumerate([( .22,90,32),(.41,182,66),(.54,277,100),(.58,367,137),(.53,458,172),(.38,543,213),(.19,634,269),(.014,727,352),(.103,750,378),(.13,764,386),(.084,749,372),(.003,726,359),(.03,738,363),(0,731,360)]):
        t=(k+1)/14
        y=height*(.37+.018*i)
        q=mul(axis(2,direction*twist),axis(0,spin-11))
        z=(-1)**i*(.026+.004*i)*math.sin(math.pi*min(1,t*1.55))**2
        x=(i-3.5)*.006*math.sin(math.pi*t)
        key=f'frame/{i}_{k}'
        fn(key,*[c(f'd{i}:{n}',move(tag,mul(q,face),y,z,x)) for n,face in enumerate(up,1)])
        frames.append(c(f'timer:{33-delay-2*k} lock{i}:0',f(key)))
fn('frames',*frames,c('timer:25 turn:1',f('park1')),c('timer:25 turn:2',f('park2')))
fn('draw',*[f('die/'+str(i)) for i in D])
fn('launch',*[c(f'lock{i}:0',f('scatter/'+str(i))) for i in D],
   *[c(f'turn:{p}',move(f'cup{p}',axis(0,sign*128),.045,sign*.14,t=5,scale=.184)) for p,sign in [(1,-1),(2,1)]])
# Reserve each landing site before sampling the next. Six separated fallback
# sites guarantee a legal result even if every random attempt is rejected.
for i in D:
    fn(f'gather/{i}',f'tag {target("k"+str(i))} remove at.reserved',
       move(f'tray{i}',up[0],0,scale=0),move(f'die{i}',up[0],0,t=6,scale=0),
       *[c(f'turn:{p}',tp(f'die{i}',.396*side,.941,.246*side)) for p,side in [(1,1),(2,-1)]])
    fn(f'scatter/{i}',s('placed',0),'execute store result storage tavern:throw yaw int 1 run random value -179..179',
       *[c('placed:0',f(f'try/{i}')) for _ in range(36)],
       *[f'execute if score #placed antler matches 0 positioned ~{x} ~0.842 ~{z} unless entity @e[tag=at.reserved,distance=..0.141] run function tavern:place/{i} with storage tavern:throw' for x in [0,-.23,.23] for z in [-.145,.145,-.235,.235]],
       *[f'execute if score #placed antler matches 0 positioned ~{x} ~0.842 ~{z} unless entity @e[tag=at.reserved,distance=..0.141] run function tavern:place/{i} with storage tavern:throw' for x,z in [(-.283,-.09),(-.283,.195),(.283,.09),(.283,-.195),(0,-.195),(0,.195)]])
    fn(f'try/{i}','execute store result storage tavern:throw x double 0.001 run random value -210..210',
       'execute store result storage tavern:throw z double 0.001 run random value -150..150',f'function tavern:sample/{i} with storage tavern:throw')
    fn(f'sample/{i}',f'$execute positioned ~$(x) ~0.842 ~$(z) unless entity @e[tag=at.reserved,distance=..0.141] run function tavern:place/{i} with storage tavern:throw')
    fn(f'place/{i}',s('placed',1),tp(f'k{i}',0,0,0),f'tag {target("k"+str(i))} add at.reserved',
       '$'+tp(f'die{i}',0,.033,0,' $(yaw) 0'),'$'+tp(f'tray{i}',0,.002,0,' $(yaw) 0'))
fn('gather',*[cmd for i in D for cmd in [c(f'lock{i}:1',f('die/'+str(i))),c(f'lock{i}:0',f(f'gather/{i}'))]])
fn('payout','kill @e[tag=at.coin,distance=..5]',s('coins',19),op('recipient','turn'),
   *[model('coin',x,1.01,0,.072,f'coin coin{k}') for k,x in enumerate([-.087,0,.087])],f('stamp'))
fn('gold','scoreboard players remove #coins antler 1',
   *[c(f'coins:{18-2*k-i} recipient:{side}',move(f'coin{k}',axis(1,90*i),-.12*i/7+.25*math.sin(math.pi*i/7),(3-2*side)*.39*i/7,(side*2-3)*.12*i/7,scale=.072*(1-(i/7)**6))) for i in range(1,8) for k in range(3) for side in [1,2]],
   c('coins:0','kill @e[tag=at.coin,distance=..5]'))
fn('tick','execute in minecraft:overworld as @e[tag=at.all] unless score @s antler = #epoch antler run kill @s',
   'execute in minecraft:overworld at @e[tag=at.root] if loaded ~-2 ~ ~-3 if loaded ~2 ~ ~3 if loaded ~2 ~ ~-3 if loaded ~-2 ~ ~3 if entity @a[distance=..12] run '+f('loop'))
fn('loop',s('busy',0),c('phase:1..8 !phase:5',f('attendance')),'execute as @e[tag=at.hit,distance=..4] if data entity @s interaction run '+f('click'),
   *[c(f'phase:1 page{p}:3',f'execute as @a[tag=at.p{p},distance=..4] if score @s antler = #game antler at @s run '+f(f'rack/look{p}')) for p in (1,2)],
   c('phase:8',f('track')),c('phase:7 cpu:1 timer:1',f('takecup')),
   c('coins:1..',f('gold')),c('timer:1..','scoreboard players remove #timer antler 1'),c('phase:2',f('frames')),c('timer:0 phase:2..4 !phase:3',f('advance')),c('timer:0 phase:6',f('advance')))
fn('attendance',s('here',0),'execute as @a[tag=at.p1,distance=..12] if score @s antler = #game antler run '+a('here',1),
   'execute as @a[tag=at.p2,distance=..12] if score @s antler = #game antler run '+a('here',1),
   c('phase:1 joined1:0',a('here',1)),c('phase:1 joined2:0',a('here',1)),c('!phase:1 ai:1',a('here',1)),c('here:2',s('away',0)),c('here:..1',a('away',1)),go('away:1200..','lobby'))
fn('click',*[f'execute if entity @s[tag=at.k{i}] run '+s('key',i) for i in range(1,46)],
   s('edge',0),*[f'execute if entity @s[tag=at.edge{i}] run '+s('edge',i) for i in (1,2)],
   'execute if score #busy antler matches 0 on target if entity @s[type=player,distance=..6,gamemode=!spectator] run '+f('input'),'data remove entity @s interaction')
fn('input',s('busy',1),s('seat',0),*[f'execute if score @s antler = #game antler if entity @s[tag=at.p{i}] run '+s('seat',i) for i in [1,2]],
   go('phase:5 key:7..9','lobby'),
   go('seat:1 key:12','sit1'),go('seat:2 key:13','sit2'),
   go('phase:0..1','setup/input'),go('key:9 seat:1..','lobby'),'execute unless score #seat antler = #turn antler run return 0',
   c('key:10 seat:1',s('key',7)),c('key:11 seat:2',s('key',7)),
   go('phase:7 key:7','takecup'),go('phase:8 key:7 shakes:2..','roll'),c('phase:8 key:7 shakes:..1',msg('§e左右转动视角，来回摇杯')),
   c('phase:3 seat:1.. key:1..8',f('play')))
gear=[(name,w,desc) for name,mesh,w,desc,*_ in ITEMS]
slots=range(len(gear))
(out/'道具图鉴.txt').write_text('\n'.join(['鹿角骰馆 · 30 件道具（面向自己右侧的展架，每排从左至右）',
   '每局限用一次，最多装备两件，合计不超过 5 点。']+[
    ('\n第'+str(1+i//10)+'排\n' if i%10==0 else '')+f'{i+1:02}  {name}  {weight}点  {desc}' for i,(name,weight,desc) in enumerate(gear)]+[
    '\n选骰奖励在合法组合第一次提交时消耗，计入本轮，继续掷仍可能损失。顺子中的 1 和 5 也计入条件。',
    '收分奖励按加收分奖励前的本轮数值和原总分判断。马蹄铁在锁定最后一颗并继续掷时触发。',
    '爆骰先用护符。若仍爆骰且有轮分，每次只用一件保分道具（红心先于药瓶），保住的分直接入账。']),encoding='utf8')
def slot(i):return (round((i%10-4.5)*.15,4),round(1.482-.174*(i//10),4))
sync=[]
for p,side in [(1,1),(2,-1)]:
    x=1.3*side
    yaw=90*side
    rack=f'rack rack{p}'
    def lateral(z):return side*(1.01+z)
    def side_label(z,y,size,text,tag,depth=.072):
        return label(x-side*depth,y,lateral(z),size,text,f'{rack} {tag}').replace('Rotation:[0f,0f]',f'Rotation:[{yaw}f,0f]')
    def side_hit(z,y,w,h,key):
        return hit(x,y,lateral(z),w,h,key).replace('"at.hit"',f'"at.hit","at.rack","at.rack{p}","at.edge{p}"')
    case=[model('reliquary',x,slot(i)[1]-.078,lateral(z),.299,rack,axis(1,-yaw)) for i in [0,10,20] for z in [-.375,.375]]
    for i,(_,mesh,*_) in enumerate(ITEMS):
        z,y=slot(i)
        case.extend([model(mesh,x,y,lateral(z),.122,f'{rack} icon icon{i}',axis(1,8-yaw)),
                     side_hit(z,y-.06,.123,.12,14+i).replace('"at.hit"','"at.hit","at.relic"'),
                     side_label(z,y-.104,.145,'',f'mark{p}_{i}')])
    for tag,y in [('scores',1.821),('pot',1.714),('msg',1.61)]:
        case.append(side_label(0,y,.31,'',f'tip{tag}_{p}'))
    for z,text,key in [(-.223,'§c清空',8),(.223,'§a完成',9)]:
        case.extend([side_label(z,.86,.326,text,'rackbutton',.131).replace('background:0','background:-570425344'),
                     side_hit(z,.836,.25,.14,key)])
    fn(f'rack/open{p}',*case,f('stamp'))
    sync.extend([c(f'!page{p}:3',f'kill @e[tag=at.rack{p},distance=..4]'),
                 c(f'page{p}:3',f'execute unless entity @e[tag=at.rack{p},distance=..4] run '+f(f'rack/open{p}'))])
    # Stable positions along the owner's left edge, outside the rolling area.
    mini=[f'kill @e[tag=at.mini{p},distance=..4]',c('mode:0','return 0'),s('index',0)]
    for i,(_,mesh,*_) in enumerate(ITEMS):
        for k,z in enumerate([.218,.071]):
            mini.append(c(f'g{p}{i}:1 index:{k}',model(mesh,-.405*side,.901,z*side,.118,f'mini mini{p} mini{p}_{i}',axis(1,0 if p==1 else 180))))
        mini.append(c(f'g{p}{i}:1',a('index',1)))
    fn(f'gear/mini{p}',*mini,f('stamp'))
fn('rack/close','kill @e[tag=at.rack,distance=..4]')
fn('rack/sync',*sync)
# Intersect two opposite 1-block selector boxes at a point along the eye ray.
fn('rack/ray','execute as @e[tag=at.relic,dx=0,dy=0,dz=0] positioned ~-1 ~-1 ~-1 if entity @s[dx=0,dy=0,dz=0] run '+f('rack/id'),
   c('look:0 steps:1..','scoreboard players remove #steps antler 1'),
   c('look:0 steps:1..','execute positioned ^ ^ ^0.025 run '+f('rack/ray')))
fn('rack/id',*[f'execute if entity @s[tag=at.k{i+14}] run '+s('look',i+1) for i in slots])
fn('rack/trace',s('look',0),s('steps',79),'execute anchored eyes positioned ^ ^ ^0.3 anchored feet run '+f('rack/ray'))
fn('setup/input',
   *[go(f'seat:0 joined{p}:0 ai:0 {trigger}',f'setup/join{p}') for p in (1,2) for trigger in [f'key:{11+p}',f'edge:{p} key:7..8']],
   'execute if score #edge antler matches 1.. unless score #seat antler = #edge antler run return 0',
   *[go(f'seat:{p} key:{43+p}',f'setup/bag{p}') for p in (1,2)],
   *[go(f'seat:{p} page{p}:3 mode:1 key:{i+14}',f'setup/on{i}_{p}') for p in (1,2) for i in slots],
   *[go(f'seat:{p} key:7..9',f'setup/key{p}') for p in (1,2)])
fn('setup/render',f('rack/sync'),f('gear/mini1'),f('gear/mini2'),f('setup/render1'),f('setup/render2'))
fn('setup/classic',s('mode',0),s('page1',2),s('page2',0),c('host:2',s('page1',0)),c('host:2',s('page2',2)),f('setup/render'))
fn('setup/mode',s('ready1',0),s('ready2',0),go('mode:1','setup/classic'),s('mode',1),f('setup/render'))
fn('setup/ai',s('tmp',1),op('tmp','ai','-='),op('ai','tmp'),s('ready1',0),s('ready2',0),f('setup/render'))
for p in (1,2):
    other=3-p
    def line(tag,*parts):return show(f'{tag}_{p}',*parts)
    def buttons(*texts):return [line('b'+str(i),text) for i,text in enumerate(texts,7)]
    def room(key):return f'setup/{key}{p}'
    page=f'page{p}'
    own=f'host:{p}'
    count=f'items{p}'
    cost=f'cost{p}'
    fn(room('reset'),*[s(f'{k}{p}',0) for k in ['joined','page','ready','cost','items']],*[s(f'g{p}{i}',0) for i in slots])
    fn(room('join'),f('sit'+str(p)),f'tag @s remove at.p{other}',f'tag @s add at.p{p}','scoreboard players operation @s antler = #game antler',
       c('host:0',s('host',p)),s(f'joined{p}',1),s('away',0),s('phase',1),c('key:7',s(page,1)),f('setup/render'))
    fn(room('leave'),'ride @s dismount',f'tag @s remove at.p{p}','scoreboard players reset @s antler',f(room('reset')),
       go(f'joined{other}:0','lobby'),s('host',other),s(f'ready{other}',0),s(f'page{other}',0),f('setup/render'))
    fn(room('empty'),line('scores','§6鹿角骰馆 · 4000'),line('pot','§b青方座位' if p==1 else '§c赤方座位'),
       line('msg','右键椅子或点入座'),*buttons('设置','入座','离桌'),
       c('ai:1',line('msg','§e电脑已入座')), *[c('ai:1',v) for v in buttons('','电脑','')])
    def tip(tag,*parts):return line('tip'+tag,*parts)
    capacity=tip('scores','§6装备 ',num(count),'/2  §e强度 ',num(cost),'/5')
    fn(room('kit'),line('pot','已装备 ',num(count),'/2  强度 ',num(cost),'/5'))
    fn(room('render'),go(f'joined{p}:0',room('empty')),go(f'{page}:3',room('rack')),go(f'{page}:1..',room('options')),
       *[c(f'ai:{ai} mode:{mode}',line('scores','§e'+('人机' if ai else '双人')+' · '+('道具' if mode else '经典')+' · 4000')) for ai in (0,1) for mode in (0,1)],
       line('pot','§b青方' if p==1 else '§c赤方',' §f右键设置查看规则'),c('mode:1',f(room('kit'))),
       line('msg','双方准备后开始'),c('ai:1',line('msg','准备后与电脑对局')),c(f'ready{p}:1',line('msg','§a已准备 · 等待对方')),
       *buttons('设置','准备','离桌'),c(f'ready{p}:1',line('b8','取消准备')))
    options=[*buttons('下一项','切换','完成'),line('scores','§6对局设置'),line('pot','§e对手：双人'),c('ai:1',line('pot','§e对手：人机')),
             line('msg','先入座者可修改'),c(f'!{own}',line('b8','桌主设置')),c(f'{page}:2 mode:0',line('pot','玩法：经典')),c(f'{page}:2 mode:1',line('pot','玩法：道具')),
             c(f'{page}:2 mode:1',line('msg','右键桌角背包选装备')),c(f'{page}:1 joined{other}:1',line('msg','双方已入座，锁定双人'))]
    hover=f'hover{p}'
    marks=[]
    tooltip=[op(hover,'look'),c('look:0',tip('pot','§e准星指向道具')),c('look:0',tip('msg','右键装备或卸下'))]
    for i,(name,weight,desc) in enumerate(gear):
        flag=f'g{p}{i}'
        at=f'look:{i+1}'
        tooltip.extend([c(f'{at} {flag}:0',tip('pot',f'§e{name} · {weight}点 §f右键装备')),
                        c(f'{at} {flag}:1',tip('pot',f'§a{name} · {weight}点 §f右键卸下')),c(at,tip('msg',desc))])
        marks.extend([c(f'{flag}:{state}',show(f'mark{p}_{i}',glyph)) for state,glyph in [(0,'§7◇'),(1,'§a◆')]])
        fn(room(f'off{i}_'),s(flag,0),a(count,-1),a(cost,-weight),f(f'gear/mini{p}'),f(room('render')))
        fn(room(f'on{i}_'),go(f'{flag}:1',room(f'off{i}_')),
           c(f'{count}:2..','return run '+tip('scores','§c最多两件，请先卸下')),
           c(f'{cost}:{6-weight}..','return run '+tip('scores','§c强度超出5点，请先卸下')),
           s(flag,1),a(count,1),a(cost,weight),f(f'gear/mini{p}'),f(room('render')))
    fn(f'rack/look{p}',f('rack/trace'),f'execute unless score #look antler = #{hover} antler at {target("root")} run '+f(f'rack/tip{p}'))
    fn(f'rack/tip{p}',capacity,*tooltip)
    fn(room('rack'),s(hover,-1),capacity,tip('pot','§e准星指向道具'),tip('msg','右键装备或卸下'),*marks,
       line('scores','§6背包已打开'),f(room('kit')),line('msg','向右转，查看道具架'),*buttons('设置','清空','完成'))
    fn(room('bag'),c('mode:0','return run '+line('msg','请先在设置中启用道具模式')),
       go(f'{page}:3',room('close')),s(f'ready{p}',0),s(page,3),f('rack/sync'),f(room('rack')))
    fn(room('close'),s(page,0),f('rack/sync'),f(room('render')))
    fn(room('clear'),s(count,0),s(cost,0),*[s(f'g{p}{i}',0) for i in slots],f(f'gear/mini{p}'),f(room('rack')))
    fn(room('options'),*options)
    fn(room('next'),s(f'ready{p}',0),a(page,1),c(f'{page}:3..',s(page,1)),f('rack/sync'),f(room('render')))
    fn(room('confirm'),s('tmp',1),op('tmp',f'ready{p}','-='),op(f'ready{p}','tmp'),
       go('ready1:1 ready2:1','start'),go(f'ai:1 ready{p}:1','start'),f('setup/render'))
    fn(room('key'),go('key:7',room('next')),go(f'key:9 {page}:0',room('leave')),c('key:9',s(page,0)),c('key:9',f('rack/sync')),go('key:9',room('render')),
       go(f'{page}:0',room('confirm')),go(f'{page}:1 {own} joined{other}:0','setup/ai'),go(f'{page}:2 {own}','setup/mode'),
       go(f'{page}:3 mode:1',room('clear')))
    fn(f'gear/cpu{p}',s(f'g{p}1',1),s(f'g{p}2',1),s(count,2),s(cost,5))
fn('start',f('rack/close'),s('bot',0),c('ai:1',s('bot',3)),c('ai:1',op('bot','host','-=')),
   *[c(f'mode:1 bot:{p}',f(f'gear/cpu{p}')) for p in (1,2)],
   f('gear/mini1'),f('gear/mini2'),
   *[c(f'mode:1 g{p}0:1',a(f'p{p}',300)) for p in (1,2)],
   s('turn',1),show('b9','结束局'),f('fresh'))
fn('fresh',s('pot',0),s('rolls',0),*[s('lock'+str(i),0) for i in D],f('ready'))
fn('ready',s('phase',7),s('cpu',0),'execute if score #turn antler = #bot antler run '+s('cpu',1),s('timer',15),s('val',0),s('shakes',0),*[s('pick'+str(i),0) for i in D],f('gather'),f('display'),
   show('b7','拿起骰杯'),show('b8','待掷'),c('turn:1',msg('§b青方 §f右键右手边的骰杯')),c('turn:2',msg('§c赤方 §f右键右手边的骰杯')))
read_yaw='execute store result score #yaw antler run data get entity @s Rotation[0] 10'
fn('takecup',s('phase',8),s('timer',31),s('lastdir',0),s('shakes',0),read_yaw,op('base','yaw'),
   *[c(f'turn:{p}',f(f'lift{p}')) for p in (1,2)],
   *[c(f'turn:{p} lock{i}:0',tp(f'die{i}',0,1.139,side*.21)) for i in D for p,side in [(1,1),(2,-1)]],
   show('b7','摇动中'),msg('§e左右移动鼠标，来回摇杯'),c('cpu:1',msg('§e电脑正在摇杯…')))
fn('track',go('cpu:1','machine'),
   *[c(f'turn:{p}',f'execute as @a[tag=at.p{p},distance=..6] if score @s antler = #game antler run '+f('motion')) for p in (1,2)])
fn('motion',read_yaw,op('diff','yaw'),op('diff','base','-='),c('diff:1801..',a('diff',-3600)),c('diff:..-1801',a('diff',3600)),
   c('diff:65.. !lastdir:1',f('right')),c('diff:..-65 !lastdir:-1',f('left')),
   c('lastdir:1 diff:1..',op('base','yaw')),c('lastdir:-1 diff:..-1',op('base','yaw')))
for key,direction in [('right',1),('left',-1)]:
    fn(key,op('base','yaw'),s('lastdir',direction),a('shakes',1),
       *[c(f'turn:{p}',move(f'cup{p}',mul(axis(0,-side*21),axis(2,-direction*side*33)),.017,0,direction*side*.065,t=3,scale=.184)) for p,side in [(1,1),(2,-1)]],
       c('shakes:2',show('b7','掷出')),c('shakes:2',msg('§e右键骰杯或「掷出」放骰')))
fn('machine',*[c(f'timer:{n}',f('right' if n%2 else 'left')) for n in (27,22,17,12,7)],go('timer:..1','roll'))
fn('roll',s('phase',2),s('timer',37),s('val',0),a('rolls',1),*[s('pick'+str(i),0) for i in D],
   show('b7','继续掷'),show('b8','收分'),c('turn:1',msg('§b青方  §f掷骰中…')),c('turn:2',msg('§c赤方  §f掷骰中…')),f('display'),f('shuffle'))
fn('shuffle',*[c(f'lock{i}:0',f'execute store result score #d{i} antler run random value 1..6') for i in D],f('launch'))
fn('advance',go('phase:2','land'),go('phase:4','next'),go('phase:6','bot'))
fn('count',s('taken',0),*[s('n'+str(i),0) for i in D],
   *[c(f'pick{i}:1',a('taken',1)) for i in D],*[c(f'pick{i}:1 d{i}:{n}',a('n'+str(n),1)) for i in D for n in D])
score=[s('val',0),s('ok',1),f('count'),s('run',0),op('f1','n1'),op('f5','n5'),s('max',0),s('free',0),
       *[op('max',f'n{i}','>') for i in D],*[c(f'lock{i}:0',a('free',1)) for i in D]]
for low,high,v in [(1,6,1500),(2,6,750),(1,5,500)]:
    t=' '.join(f'n{i}:1..' for i in range(low,high+1))
    score.extend([c(t,s('run',1)),c(t,s('val',v)),*[c(f'val:{v}',f'scoreboard players remove #n{i} antler 1') for i in range(low,high+1)]])
for n in D:
    if n not in (1,5):score.append(c(f'n{n}:1..2',s('ok',0)))
    for count in D:
        points=(1000 if n==1 else 100*n)*2**(count-3) if count>=3 else {1:100,5:50}.get(n,0)*count
        if points:score.append(c(f'n{n}:{count}',a('val',points)))
pick,spend,bank,bust=[],[],[],[]
for i,(_,_,_,_,event,condition,points) in enumerate(ITEMS):
    for p in (1,2):
        flag=f'g{p}{i}'
        active=f'turn:{p} {flag}:1 {condition}'
        if event=='pick':
            pick.append(c(active,a('val',points)))
            spend.append(c(active,s(flag,0)))
        if event=='bank':
            bank.extend([c(active,a('pot',points)),c(active,s(flag,0))])
        if event=='bust':
            key=f'gear/save{p}_{i}'
            amount=[op('saved','pot'),s('two',2),op('saved','two','/='),s('cap',300),op('saved','cap','<')] if points<0 else [s('saved',points)]
            fn(key,*amount,op('saved','pot','<'),s(flag,0),op(f'p{p}','saved','+='),op('pot','saved','-='),
               msg('§e爆骰保住 ',num('saved'),' 分'),f('display'),go(f'p{p}:4000..','win'))
            bust.append(go(active,key))
fn('score',*score,c('val:0',s('ok',0)),c('ok:0',s('val',0)),c('mode:1 ok:1',f('gear/preview')))
fn('gear/preview',*pick)
fn('gear/spend',*spend)
fn('gear/bank',op('amount','pot'),*[cmd for p in (1,2) for cmd in [c(f'turn:{p}',op('prior',f'p{p}')),c(f'turn:{p}',op('gap',f'p{3-p}'))]],op('gap','prior','-='),*bank)
fn('gear/save',*bust)
fn('gear/rescue',*[c(f'turn:{p}',s(f'g{p}1',0)) for p in (1,2)],f('ready'),msg('§e护符生效 · 本轮保留，再摇一次'))
fn('land',s('phase',3),*[c(f'lock{i}:0',s(f'pick{i}',1)) for i in D],f('count'),
   s('straight',0),c('n2:1.. n3:1.. n4:1.. n5:1.. n1:1..',s('straight',1)),c('n2:1.. n3:1.. n4:1.. n5:1.. n6:1..',s('straight',2)),
   *[c(f'd{i}:{n} n{n}:1..2 straight:0',s(f'pick{i}',0)) for i in D for n in [2,3,4,6]],
   *[c(f'straight:1 d{i}:6',s(f'pick{i}',0)) for i in D],
   *[s(f'dup{n}',0) for n in D],
   *[cmd for i in D for n in [2,3,4,6] for cmd in [c(f'straight:1.. pick{i}:1 d{i}:{n} dup{n}:1',s(f'pick{i}',0)),c(f'straight:1.. pick{i}:1 d{i}:{n}',s(f'dup{n}',1))]],
   f('score'),*[go(f'ok:0 mode:1 turn:{p} g{p}1:1','gear/rescue') for p in (1,2)],go('ok:0','bust'),go('cpu:1','think'),
   *[s(f'pick{i}',0) for i in D],f('preview'))
fn('think',s('phase',6),s('timer',36),msg('电脑正在挑选骰子…'),f('display'),f('draw'))
fn('bot',s('key',7),op('tmp','pot'),op('tmp','val','+='),c('tmp:450..',s('key',8)),*[c(f'bot:{p}',op('tmp',f'p{p}','+=')) for p in (1,2)],c('tmp:4000..',s('key',8)),f('commit'))
fn('bust',s('phase',4),s('timer',42),c('turn:1',msg('§b青方爆骰！ §f损失 ',num('pot'),' 分')),c('turn:2',msg('§c赤方爆骰！ §f损失 ',num('pot'),' 分')),f('display'),f('draw'),c('mode:1',f('gear/save')))
fn('preview',f('score'),c('turn:1',msg('§b青方  §f右键选骰，再续掷或收分')),c('turn:2',msg('§c赤方  §f右键选骰，再续掷或收分')),
   c('taken:1.. ok:0',msg('§c所选骰子中有未计分的骰子')),f('display'),f('draw'))
fn('play',go('key:1..6','toggle'),go('ok:1','commit'),msg('§e请先选出一组能计分的骰子'))
fn('toggle',*[c(f'key:{i} lock{i}:0',f('toggle/'+str(i))) for i in D],f('preview'))
for i in D:fn('toggle/'+str(i),s('tmp',1),op('tmp',f'pick{i}','-='),op(f'pick{i}','tmp'))
fn('commit',c('mode:1',f('gear/spend')),op('pot','val','+='),go('key:8','bank'),*[c(f'pick{i}:1',s(f'lock{i}',1)) for i in D],
   c(' '.join(f'lock{i}:1' for i in D),f('hot')),f('ready'))
fn('hot',*[s(f'lock{i}',0) for i in D],*[cmd for p in (1,2) for cmd in [c(f'mode:1 turn:{p} g{p}27:1',a('pot',350)),c(f'mode:1 turn:{p}',s(f'g{p}27',0))]])
fn('bank',f('payout'),c('mode:1',f('gear/bank')),
   *[c(f'turn:{i}',op(f'p{i}','pot','+=')) for i in [1,2]],go('p1:4000..','win'),go('p2:4000..','win'),f('next'))
fn('next',s('tmp',3),op('tmp','turn','-='),op('turn','tmp'),f('fresh'))
fn('win',s('phase',5),s('pot',0),s('val',0),f('display'),c('turn:1',msg('§b青方胜出！')),c('turn:2',msg('§c赤方胜出！')),show('b7','回大厅'),show('b8','回大厅'),show('b9','离桌'))
shutil.make_archive(str(out/'Antler-26.2'),'zip',root)
test=Path('antler-tests/check')
if test.exists():shutil.rmtree(test)
shutil.copytree(root,test)
root=test
write('data/tavern/test_instance/check.json',j(dict(type='minecraft:function',environment='tavern:test',function='minecraft:always_pass',max_ticks=10,required=True,setup_ticks=100,structure='minecraft:empty')))
write('data/tavern/test_environment/test.json',j(dict(type='minecraft:all_of',definitions=[
    dict(type='minecraft:game_rules',rules={'minecraft:max_command_sequence_length':3000000}),
    dict(type='minecraft:function',setup='tavern:test')])))
fn('test',f('load'),'forceload add 8 8','schedule function tavern:run 60t')
fn('run','execute positioned 8 80 8 run '+f('simulate'))
def check(t,name):return c(t,'say ANTLER_'+name)
def dice(d):return [s(f'd{i}',int(v)) for i,v in enumerate(d,1)]
def press(p,k):return [s('key',k),f'execute as @e[tag=at.test{p},limit=1] run '+f('input')]
def toss(p):return [*press(p,9+p),f('right'),f('left'),*press(p,9+p)]
def keys(p,*vals):return [cmd for v in vals for cmd in press(p,v)]
tests=[f('build'),s('edge',0),'execute store result score #hits antler if entity @e[tag=at.hit,distance=..4]',check('hits:26','BOARD'),
       *[ent('marker',(0,0,0),f'test{i}','data:{}') for i in [1,2]],
       'execute store result score #models antler if entity @e[tag=at.die,type=item_display,nbt={item:{components:{"minecraft:item_model":"tavern:die"}}}]',check('models:6','DICE'),
       *keys(1,12,8),check('phase:1','WAIT'),*keys(2,13,8),check('phase:7 ai:0','DUEL'),
       'execute as @e[tag=at.seat1] on passengers if entity @s[tag=at.test1] run say ANTLER_SEAT1',
       'execute as @e[tag=at.seat2] on passengers if entity @s[tag=at.test2] run say ANTLER_SEAT2',
       *press(2,11),check('phase:7','CUPAUTH'),*press(1,10),*press(1,10),check('phase:8 shakes:0','NOSKIP'),
       'execute as @e[tag=at.test1] run data merge entity @s {Rotation:[12f,0f]}',
       'execute as @e[tag=at.test1] run '+f('motion'),
       'execute as @e[tag=at.test1] run data merge entity @s {Rotation:[-8f,0f]}',
       'execute as @e[tag=at.test1] run '+f('motion'),check('shakes:2','SHAKE'),*press(1,10),check('phase:2','POUR'),
       'execute store result score #total antler if entity @e[tag=at.reserved,distance=..2]',check('total:6','SCATTER'),
       s('fail',0),
       *[f'execute at {target("k"+str(i))} unless entity @e[tag=at.die{i},distance=..0.19] run '+a('fail',1) for i in D],
       check('fail:0','TARGET'),
       *dice('152346'),*[f('loop') for _ in range(10)],
       'execute if entity @e[tag=at.die1,nbt={interpolation_duration:2}] run say ANTLER_FLIGHT',
       *[f('loop') for _ in range(27)],check('timer:0 phase:3 d1:1 d2:5 d3:2 d4:3 d5:4 d6:6','LAND'),
       *press(2,1),check('pick1:0','AUTH'),*press(1,1),check('val:100','PICK'),
       'execute if entity @e[tag=at.tray1,nbt={item:{components:{"minecraft:item_model":"tavern:picked"}}}] run say ANTLER_LIFT',
       'data get entity @e[tag=at.pot,limit=1] text',
       *press(1,3),*press(1,8),check('phase:3 val:0','INVALID'),*press(1,3),*press(1,7),check('lock1:1 pot:100','LOCK'),
       *toss(1),*[f('loop') for _ in range(12)],'execute if entity @e[tag=at.tray1,nbt={item:{components:{"minecraft:item_model":"tavern:held"}}}] if entity @e[tag=at.die1,nbt={interpolation_duration:3}] run say ANTLER_STILL',
       *dice('123462'),f('land'),check('phase:4','BUST'),f('advance'),check('pot:0 turn:2','PASS'),
       *toss(2),*dice('123456'),f('land'),*[cmd for i in D for cmd in press(2,i)],check('val:1500','RUN'),*press(2,7),check('pot:1500 lock1:0 lock6:0','HOT'),
       *dice('111111'),f('land'),*[cmd for i in D for cmd in press(2,i)],*press(2,8),check('phase:5 p2:9500','WIN'),
       'execute if entity @e[tag=at.coin] run say ANTLER_PAYOUT',*[f('loop') for _ in range(19)],'execute unless entity @e[tag=at.coin] run say ANTLER_PAID',
       *press(2,7),*keys(1,12,7,8,9,8),*toss(1),*dice('522344'),f('land'),*press(1,1),*press(1,8),check('ai:1 turn:2 p1:50','SOLO'),
       *[f('loop') for _ in range(48)],check('phase:2 shakes:5','AUTOCUP'),
       *dice('223456'),f('land'),check('phase:6 val:750','BOT'),f('advance'),check('p2:750 turn:1','BANK'),
       *[s(f'pick{i}',1) for i in D]]
for d,v in [('111555',1500),('123455',550),('222222',1600),('111155',2100),('234561',1500),('222334',0),('123451',600),('666666',4800)]:
    tests.extend([*dice(d),f('score'),check('val:'+str(v),d)])
fn('spacing','execute store result score #neighbors antler if entity @e[tag=at.reserved,distance=..0.141]',c('!neighbors:1',a('faults',1)))
fn('inspect','execute store result score #total antler if entity @e[tag=at.reserved,distance=..2]',c('!total:6',a('faults',1)),
   'execute at @e[tag=at.reserved] run '+f('spacing'),
   *[f'execute at {target("k"+str(i))} unless entity @e[tag=at.die{i},distance=..0.04] run '+a('faults',1) for i in D])
fn('stress',*[s(f'lock{i}',0) for i in D],f('gather'),f('launch'),f('inspect'),
   'data modify storage tavern:test pos set from entity '+target('die1')+' Pos',s('lock1',1),f('gather'),f('launch'),f('inspect'),
   'execute store success score #moved antler run data modify storage tavern:test pos set from entity '+target('die1')+' Pos',c('moved:1',a('faults',1)))
extras=[s('mode',1),s('turn',1),s('issues',0),f('setup/reset1')]
for i,(ds,total) in enumerate([('1',200),('15',325),('11',400),('55',325),('15',375),('333',525),('1115',1350),
                              ('12345',900),('2222',900),('123456',2100),('1',400),('1',225),('1',350),('5',175)],5):
    extras.extend([s('rolls',3 if i==17 else 1),s('pot',300),s(f'g1{i}',1),*dice(ds),
       *[s(f'pick{k}',int(k<=len(ds))) for k in D],*[s(f'lock{k}',int(i==15 and k>1)) for k in D],
       f('score'),c(f'!val:{total}',a('issues',1)),f('gear/spend'),c(f'!g1{i}:0',a('issues',1))])
for i,amount,total in [(19,300,525),(20,700,1000),(21,200,375),(22,300,625),(23,250,475),(24,200,450),(28,100,375)]:
    extras.extend([s('pot',amount),s('p1',3000 if i==23 else 0),s('p2',500 if i==22 else 0),s('free',2),s(f'g1{i}',1),
        f('gear/bank'),f('gear/bank'),c(f'!pot:{total}',a('issues',1))])
for i,amount,total in [(25,800,300),(26,150,100),(29,1050,800)]:
    extras.extend([s('pot',amount),s('p1',0),s(f'g1{i}',1),f('gear/save'),f('gear/save'),c(f'!p1:{total}',a('issues',1))])
extras.extend([s('g127',1),s('pot',100),f('hot'),f('hot'),check('pot:450 issues:0','NEW25')])
fn('simulate',*tests,s('away',1199),f('loop'),check('phase:0','VACATE'),
   *keys(2,13,7,8,7,8,45,14),check('host:2 ai:1 mode:1 cost2:4','REDHOST'),
   'execute store result score #icons antler if entity @e[tag=at.icon,type=item_display]',check('icons:30','MODELS'),
   'execute if entity @e[tag=at.mini2_0] unless entity @e[tag=at.rack1] run say ANTLER_MINI',
   s('miss',0),*[cmd for i in slots for side in [-1] for cmd in [
       f'execute positioned ~ ~1.78 ~{side*1.01} facing ~{1.3*side} ~{slot(i)[1]-1.78:.3f} ~{slot(i)[0]*side} run '+f('rack/trace'),
       c(f'!look:{i+1}',a('miss',1))]],check('miss:0','AIM'),
   'execute positioned ~ ~1.308 ~-1.01 rotated 90 0 run '+f('rack/trace'),check('look:0','GAP'),
   *keys(2,15),check('items2:1 cost2:4 g21:0','LIMIT'),
   *keys(2,18,9,8),check('phase:7 bot:1 cost1:5 cost2:5 p2:300 cpu:1','AIKIT'),
   'execute unless entity @e[tag=at.rack] run say ANTLER_CLOSED',
   *dice('223346'),f('land'),check('g11:0 phase:7 turn:1','RESCUE'),f('land'),check('phase:4','ONCE'),
   f('advance'),*dice('522346'),f('land'),*keys(2,1),check('val:125 g24:1','BELL'),*keys(2,8),check('p2:425 g24:0','SPEND'),
   *dice('111234'),f('land'),f('bot'),check('p1:1150','PURSE'),*keys(2,9),
   *keys(1,12,7,7,8,44,16,17,18),check('items1:2 cost1:4 g14:0','SLOTS'),
   check('page1:3 g12:1','PURSEPAGE'),*keys(1,16),check('items1:1 cost1:2 g12:0','UNEQUIP'),
   *keys(2,13,45,15),check('cost1:2 cost2:3 page1:3 page2:3','TWO'),
   'execute store result score #icons antler if entity @e[tag=at.icon]',check('icons:60','BOTH'),
   *[cmd for i in slots for cmd in [
       f'execute positioned ~ ~1.78 ~1.01 facing ~1.3 ~{slot(i)[1]-1.78:.3f} ~{slot(i)[0]} run '+f('rack/trace'),
       c(f'!look:{i+1}',a('miss',1))]],check('miss:0','SIDE'),
   s('edge',2),*keys(1,17),check('g13:1','EDGE'),s('edge',0),
   *keys(2,8),check('items2:0 cost2:0 items1:1','RESETKIT'),
   'execute unless entity @e[tag=at.mini2] if entity @e[tag=at.mini1_3] run say ANTLER_MINICLEAR',
   *keys(1,9,14),'execute if entity @e[tag=at.rack] if score #cost1 antler matches 2 run say ANTLER_SHARED',
   *keys(2,7,7,8,9,8),check('mode:1 ready2:1','HOSTONLY'),*keys(1,8),
   *dice('333246'),f('land'),*keys(1,1,2,3),check('val:500','FANG'),
   *keys(1,9,12),*keys(2,13,9),check('phase:1 joined2:0 joined1:1','LEAVE'),
   *keys(2,13),*keys(1,9),check('phase:1 host:2 joined1:0 joined2:1','TRANSFER'),
   *keys(2,7,7,8,45,43),check('g229:1 cost2:5','LASTSLOT'),*extras,s('faults',0),s('turn',1),
   *[f('stress') for _ in range(32)],check('faults:0','STRESS64'),f('remove'),'execute unless entity @e[tag=at.all] run say ANTLER_CLEAR')
