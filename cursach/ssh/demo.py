from bit_view import show_pixels, show_plain
import csv, subprocess, sys, os
from pathlib import Path
from statistics import median
root=Path(__file__).resolve().parent
os.chdir(root)
saved=root/'photo_20261217_000633'
py=[sys.executable,'-X','utf8']
def show(folder):
    with (folder/'packets.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f,delimiter=';'))
    print('Папка',folder.name)
    print('Первый цикл. В каждой строке показан один файл.')
    for i in [1,2,3]:
        group=[r for r in rows if int(r['trial'])==i]
        parts=[int(r['tcp_bytes']) for r in group]
        print('\n',group[0]['file']+'.png', '   Размер PNG в байтах', (folder/(group[0]['file']+'.png')).stat().st_size)
        print('Номера кадров      ', '  '.join(r['frame'] for r in group))
        print('Данные TCP в байтах', ' + '.join(map(str,parts)), '=',sum(parts))
        print('Паузы в мс         ', '  '.join(r['delta_ms'] for r in group[1:]))
    print('\nСравниваем control (без текста) и stego (с текстом).')
    with (folder/'trials.csv').open(encoding='utf-8-sig') as f:
        trials=list(csv.DictReader(f,delimiter=';'))
    for n in ('control','stego'):
        g=[r for r in trials if r['file']==n]
        print(n,len(g),'передач. Медиана времени от первого до последнего сегмента, мс',round(median(float(r['duration_ms']) for r in g),5))
def decode(folder):
    result=subprocess.run(py+[str(root/'decode.py')],cwd=folder,input=(folder/'key.bin').read_bytes().hex()+'\n',text=True,capture_output=True,check=True)
    show_plain(result.stdout.strip(), 'WINDOWS')
while True:
    print("""
  1  Опыт из отчёта. Биты до и после записи, расшифровка на Windows
  2  Опыт из отчёта. Показать кадры, байты и паузы из CSV
  3  Открыть график и снимок Wireshark из отчёта
  4  Новый опыт. Показать биты, передать файлы и расшифровать на Kali
  0  Выход""")
    k=input('Введите номер и нажмите Enter > ').strip()
    if k=='0':break
    try:
        if k=='1':
            print('Сверяем сохранённые изображения из отчёта.',flush=True)
            subprocess.run(py+['verify.py'],cwd=saved,check=True)
            show_pixels(saved)
            decode(saved)
        elif k=='2':show(saved)
        elif k=='3':
            os.startfile(saved/'report.html')
            os.startfile(root/'screenshots'/'packets.png')
        elif k=='4':
            print('Запустите Kali в VMware. Введите пароль Kali, при вводе он не виден.')
            print('После входа ждите около 25 секунд. Будет 90 передач.')
            old=set(root.glob('photo_*'))
            subprocess.run(py+['lab.py'],check=True)
            folder,=set(root.glob('photo_*'))-old
            show(folder)
            print('Открыть в Wireshark на Kali:', '/home/shabinko/'+folder.name+'/traffic.pcapng')
            print('Фильтр: tcp.dstport == 22 && tcp.len > 0')
        else:continue
    except Exception as e:
        print('Операция не завершена.',e)
        if k=='4':print('Проверьте в Kali: hostname -I и systemctl is-active ssh. Ожидается 192.168.77.128 и active. Для показа без сети доступны 1–3.')
    input('\nEnter — вернуться в меню ')
