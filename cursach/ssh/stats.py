import statistics as st,csv
from pathlib import Path
def table(file,rows):
    with open(file,'w',encoding='utf-8-sig',newline='') as f: csv.writer(f,delimiter=';').writerows(rows)
names=['original','control','stego']
order=[names[(i+j)%3] for i in range(30) for j in range(3)]
groups=[]
for line in Path('frames.tsv').read_text().splitlines():
    num,t,l,p=line.split()
    t=float(t)*1000
    if not groups or t-prev>80: groups.append([])
    groups[-1].append((int(num),t,int(l),int(p)))
    prev=t
print(len(groups),set(map(len,groups)))
assert len(groups)==len(order)
packets=[['trial','file','frame','time_ms','frame_bytes','tcp_bytes','delta_ms']]
trials=[['trial','file','frames','tcp_bytes','duration_ms','median_gap_ms']]
for i,(name,g) in enumerate(zip(order,groups),1):
    gaps=[]
    for j,(num,t,l,p) in enumerate(g):
        if j: gaps.append(round(t-g[j-1][1],6))
        packets.append([i,name,num,round(t,6),l,p,gaps[-1] if j else ''])
    trials.append([i,name,len(g),sum(x[3] for x in g),round(sum(gaps),6),st.median(gaps)])
table('packets.csv',packets)
table('trials.csv',trials)
summary=[['file','size','runs','median_frames','median_tcp_bytes','median_duration_ms','median_of_median_gaps_ms']]
for n in names:
    a=[r for r in trials if r[1]==n]
    summary.append([n,Path(n+'.png').stat().st_size,len(a)]+[round(st.median(r[k] for r in a),6) for k in range(2,6)])
    print(summary[-1])
table('summary.csv',summary)
