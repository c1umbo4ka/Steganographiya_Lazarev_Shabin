from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import sys,getpass
key=bytes.fromhex(getpass.getpass('Key hex: ') if sys.stdin.isatty() else input())
raw=Image.open('stego.png').convert('RGBA').tobytes()
def read(n):
    return int(''.join(str(b&1) for b in raw[2:32*n:4]),2).to_bytes(n,'big')
p=read(2+int.from_bytes(read(2),'big'))[2:]
print(AESGCM(key).decrypt(p[:12],p[12:],None).decode())
