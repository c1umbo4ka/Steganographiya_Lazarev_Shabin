from PIL import Image
a = Image.open('control.png').tobytes()[2::4]
b = Image.open('stego.png').tobytes()[2::4]
bits = ''.join(str(v & 1) for v in b[:344])
out = bytearray(a)
for j, bit in enumerate(bits):
    out[j] = (a[j] & 254) | int(bit)
print('Пиксель x    B до     Бит    B после')
for j in range(8,16):
    print(f'{j:9} {a[j]:7} {bits[j]:>7} {out[j]:10}')
print('Совпадение с stego.png:',out == b)
print('Изменено пикселей:', sum(x!=y for x,y in zip(a,b)))
