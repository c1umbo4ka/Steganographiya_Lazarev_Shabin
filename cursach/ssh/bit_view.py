from pathlib import Path
from PIL import Image

def show_pixels(folder):
    def blue(name):
        with Image.open(Path(folder) / name) as im:
            return im.convert('RGBA').getchannel('B').tobytes()
    a, b = blue('control.png'), blue('stego.png')
    if len(a) != len(b) or len(b) < 16:
        raise ValueError('Проверьте размеры изображений.')
    length = int(''.join(str(x & 1) for x in b[:16]), 2)
    count = 16 + 8 * length
    if count > len(b) or length < 28:
        raise ValueError('Неверная длина блока в PNG.')
    print('\n1. ДО ЗАПОЛНЕНИЯ  /  2. ПОСЛЕ ЗАПОЛНЕНИЯ')
    print('Берём последний бит синего цвета каждого пикселя по порядку.')
    print('Пример для пикселей с 8 по 15. Звёздочка означает изменение.')
    print('Пиксель   Синий до   Синий после   Младший бит')
    for i in range(8,16):
        print(f'{i:7}   {a[i]:08b}   {b[i]:08b}      {a[i]&1} -> {b[i]&1}', '*' if a[i]!=b[i] else '')
    print(f'\nВсего позиций — {count}. Каждая группа из 8 бит даёт один байт.')
    print('Первые 16 бит после записи задают длину блока в байтах.')
    for start in range(0,count,48):
        stop=min(start+48,count)
        print(f'Пиксели {start}–{stop-1}')
        for label,values in [('До    ',a),('После ',b)]:
            print(label,' '.join(''.join(str(x&1) for x in values[i:i+8]) for i in range(start,stop,8)))
    print(f'Длина блока {length} байт. Изменено {sum(x!=y for x,y in zip(a,b))} из {count} пикселей.')
    print(f'После длины идут 12 байт одноразового значения, {length-28} байт шифротекста и 16 байт тега проверки.',flush=True)

def show_plain(message, system):
    data=message.encode('utf-8')
    print(f'\n3. ПОСЛЕ РАСШИФРОВКИ НА {system} — битов в тексте: {len(data)*8}')
    for i in range(0,len(data),7):
        part=data[i:i+7]
        print(' '.join(f'{x:08b}' for x in part))
        print(' '.join(f'{chr(x):^8}' if 32<=x<=126 else '        ' for x in part))
    print('Восстановленное сообщение:',message,flush=True)

