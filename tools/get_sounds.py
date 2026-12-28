"""Copies the CC0 / home-made sounds we use from the older project and writes data/sounds.json (name -> number of variants)."""
import os,re,shutil,json,sys
O=sys.argv[1]; D='game/assets/snd'; A=os.listdir(O+'/audio'); C=os.listdir(O+'/creatures/snd')
want=[f for f in A if re.match(r'(amb_(cavern|crypt|forest|halls|burrow)|bats|battle_far|blade_swing|bone_rattle|break_(wood|bone|ceramic)|chain|cloth_flap|crouch|door_|drip|fire_crackle|impact_(bone|dirt|metal|stone|wood|cloth|ceramic)|kick|land|lantern|latch|pickup|rat_scratch|root_creak|scrape|splash|step_(stone|dirt|wood|foliage|wet)|jump|throw|wind_|coins|jars|forest_night|swim)',f)]
who={'goblin':'krob','goblin_b':'grobe','skeleton':'skel_light','kobold':'gribbl','brigand':'hunter','wolf':'hound_howl','lion':'hound_gnash','bear':'ogre','beetle_ember':'beetle','crab_spider':'crab_spider'}
want2={f:f for f in C if re.match(r'(arrow_hit|blade_|block_shield|blood_spray|body_fall|bone_snap|heartbeat|parry_ring|sword_|adrenaline|ghoul_bride_sig_sob|ghoul_monk_sig_pray|fire_catch)',f)}
for n,o in who.items():
    for f in C:
        m=re.match(o+r'_(alert|attack|death|hurt|idle)((_\d+)?\.mp3)$',f)
        if m: want2[f]=f'{n}_{m[1]}{m[2]}'
        m=re.match(o+r'_sig_(\w+?)((_\d+)?\.mp3)$',f)
        if m: want2[f]=f'{n}_sig_{m[1]}{m[2]}'
os.makedirs(D,exist_ok=True)
for f in want: shutil.copy(f'{O}/audio/{f}',f'{D}/{f}')
for a,b in want2.items(): shutil.copy(f'{O}/creatures/snd/{a}',f'{D}/{b}')
idx={}
for f in sorted(os.listdir(D)):
    if f.endswith('.mp3'): m=re.match(r'(.+?)(?:_(\d+))?\.mp3$',f); idx.setdefault(m[1],[]).append(f)
json.dump(idx,open('game/data/sounds.json','w'),indent=0); print(len(want)+len(want2),'files',sum(os.path.getsize(f'{D}/{f}') for f in os.listdir(D))//1000000,'MB'); print([k for k in idx if k.split('_')[0] in who])
