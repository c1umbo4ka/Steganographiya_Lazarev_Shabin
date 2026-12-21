from pathlib import Path
from random import Random
from statistics import mean
import csv

OUT = Path(__file__).resolve().parent
BITS = ''.join(format(x, '08b') for x in b'lazarevshabin')
N = len(BITS)

def sample(rng, noise, shift):
    # Две задержки на бит, все значения в миллисекундах
    clean = [20 + rng.randint(-noise, noise)
             for _ in range(2 * N)]
    marked = clean.copy()
    for i, bit in enumerate(BITS):
        d = shift if bit == '1' else -shift
        marked[2*i] += d
        marked[2*i+1] -= d
    return clean, marked

def score(x):
    m = mean(x)
    return -mean((a-m)*(b-m)
                 for a, b in zip(x[::2], x[1::2]))

def save(name, fields, rows):
    with (OUT / name).open('w', newline='',
                             encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(fields)
        w.writerows(rows)

def example():
    a, b = sample(Random(7), 3, 4)
    diff = [y-x for x, y in zip(a, b)]
    bits = ''.join('1' if d > 0 else '0'
                   for d in diff[::2])
    msg = bytes(int(bits[i:i+8], 2)
                for i in range(0, N, 8))
    assert sum(a) == sum(b) and bits == BITS
    for name, data in [('empty', a), ('filled', b),
                       ('difference', diff)]:
        save(name+'.csv', ['i', 'ms'],
             enumerate(data, 1))
    print( msg.decode(), sum(a), score(a), score(b))

def experiment():
    rng = Random(2026)
    train = sorted(score(sample(rng, 3, 0)[0])
                   for _ in range(1000))
    limit = train[949]
    rows = []
    for noise in (1, 3, 6):
        trials = [rng.getrandbits(64) for _ in range(500)]
        for shift in (0, 1, 2, 4):
            scores = [score(sample(Random(s), noise,
                                   shift)[1])
                      for s in trials]
            hits = sum(v > limit for v in scores)
            rows.append([noise, shift, limit,
                         round(mean(scores), 4), hits,
                         round(hits/5, 1)])
            print(*rows[-1])
    save('results.csv', ['noise', 'shift', 'limit',
         'mean_score', 'hits', 'percent'], rows)

if __name__ == '__main__':
    example()
    experiment()

