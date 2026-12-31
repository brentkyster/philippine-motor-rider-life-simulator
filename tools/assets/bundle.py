# packs every finished model into game/pack: python bundle.py <work dir> <game/pack> name...
import sys, json, os, shutil
o, d, *names = sys.argv[1:]; os.makedirs(d, exist_ok=True); J = {}; blob = b''
for n in names:
    m = json.load(open(f'{o}/{n}.json')); b = open(f'{o}/{n}.bin', 'rb').read(); blob += b'\0' * (-len(blob) % 4); m['at'] = len(blob); blob += b; J[n] = m
    for s in ('', '_m'):
        if os.path.exists(f'{o}/{n}{s}.webp'): shutil.copy(f'{o}/{n}{s}.webp', d)
json.dump(J, open(f'{d}/pack.json', 'w'), separators=(',', ':')); open(os.path.dirname(os.path.abspath(__file__)) + '/../work/pack.bin', 'wb').write(blob); print(len(J), 'models', len(blob) // 1024, 'KB', sum(os.path.getsize(f'{d}/{f}') for f in os.listdir(d)) // 1024, 'KB total')
# text copy that every host will serve
import base64; json.dump([base64.b64encode(blob).decode()], open(f'{d}/bin.json', 'w'))
