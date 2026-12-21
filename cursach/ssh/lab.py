import base64, getpass, os, sys, time, io, hashlib, csv, statistics as st
from pathlib import Path
import paramiko
from bit_view import show_pixels, show_plain
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

root=Path(__file__).resolve().parent
os.chdir(root)
ip='192.168.77.128'
hostkey='AAAAC3NzaC1lZDI1NTE5AAAAIJcv84gOOc7EunTrwt3aaq+XK5X93YiGUWqKsTtWKrm2'
pw=sys.stdin.readline().strip() if '--stdin' in sys.argv else getpass.getpass('Kali password: ')
def connect():
    c=paramiko.SSHClient()
    c.get_host_keys().add(ip,'ssh-ed25519',paramiko.Ed25519Key(data=base64.b64decode(hostkey)))
    c.connect(ip,username='shabinko',password=pw,look_for_keys=False,allow_agent=False,timeout=6)
    return c
ctrl=connect()
def run(cmd):
    _,out,err=ctrl.exec_command(cmd)
    s=out.read().decode().strip()
    if out.channel.recv_exit_status(): raise RuntimeError(err.read().decode())
    return s
iface=run(r"ip -o -4 addr show | awk '/192[.]168[.]77[.]128\// {print $2; exit}'")
print(iface,run('dumpcap -D; python3 -c "import PIL,cryptography"'))
if '--check' in sys.argv: sys.exit()
assert iface and iface.isalnum()
folder='photo_'+time.strftime('%Y%m%d_%H%M%S')
run('mkdir '+folder)
Path(folder).mkdir()
os.chdir(folder)
original=Image.open(root/'image.png').convert('RGBA')
Path('original.png').write_bytes((root/'image.png').read_bytes())
original.save('control.png')
key=AESGCM.generate_key(256)
Path('key.bin').write_bytes(key)
nonce=os.urandom(12)
payload=nonce+AESGCM(key).encrypt(nonce,b'lazarevshabin',None)
bits=''.join(f'{b:08b}' for b in len(payload).to_bytes(2,'big')+payload)
raw=bytearray(original.tobytes())
changes=[]
for j,b in enumerate(bits):
    idx=4*j+2
    before=raw[idx]
    raw[idx]=(before&254)|int(b)
    if before!=raw[idx]: changes.append([j%original.width,j//original.width,before,raw[idx]])
Image.frombytes('RGBA',original.size,bytes(raw)).save('stego.png')
def table(file,rows):
    with open(file,'w',encoding='utf-8-sig',newline='') as f: csv.writer(f,delimiter=';').writerows(rows)
table('pixels.csv',[['x','y','blue_before','blue_after']]+changes)
show_pixels(Path.cwd())
print('Идёт передача 90 файлов и запись трафика. Подождите около 25 секунд.',flush=True)
data=connect()
s=data.open_sftp()
addr,port=data.get_transport().sock.getsockname()
cap=folder+'/traffic.pcapng'
_,out,err=ctrl.exec_command(f"dumpcap -q -i {iface} -f 'host {addr} and tcp port {port} and tcp port 22' -a duration:22 -w {cap}")
time.sleep(1)
if out.channel.exit_status_ready(): raise RuntimeError(err.read())
names=['original','control','stego']
order=[]
for i in range(30):
    for name in names[i%3:]+names[:i%3]:
        file=name+'.png'
        with s.open(folder+'/'+file,'wb') as f: f.write(Path(file).read_bytes())
        order.append(name)
        time.sleep(.16)
print('Sent',len(order),len(changes),folder,flush=True)
out.read()
if out.channel.recv_exit_status(): raise RuntimeError(err.read())
s.close()
data.close()
with ctrl.open_sftp() as files:
    files.get(cap,'traffic.pcapng')
    files.put(str(root/'decode.py'),folder+'/decode.py')
for n in names:
    f=n+'.png'
    assert run(f'sha256sum {folder}/{f}').split()[0]==hashlib.sha256(Path(f).read_bytes()).hexdigest()
inp,stdout,stderr=ctrl.exec_command(f'cd {folder} && python3 decode.py')
inp.write(key.hex()+'\n')
inp.flush()
msg=stdout.read().decode().strip()
assert msg=='lazarevshabin',stderr.read()
print('Verified',msg)
show_plain(msg, 'KALI')
rows=run(f"tshark -r {cap} -Y 'tcp.dstport==22 && tcp.len>0' -T fields -e frame.number -e frame.time_relative -e frame.len -e tcp.len")
Path('frames.tsv').write_text(rows)
ctrl.close()
exec((root/'stats.py').read_text(encoding='utf8'))


