"""Force rollback immediately after each attempted write, then retry it."""
import csv
from contract import fixtures, save
from scripted import run

if __name__ == '__main__':
    with open('scripted.csv') as f:
        baseline = {(r['layout'], r['prior'], r['order'], int(r['cut'])): r['events']
                    for r in csv.DictReader(f) if r['policy'] == 'unit'}
    out = []
    for case in fixtures():
        for cut in (-1, 1):
            for fault in range(3):
                row = run(*case, 'unit', cut, fault=fault)
                assert row['events'] == baseline[*case, cut]
                out.append(dict(**row, fault=fault))
    save('rollback', out)
    print(len(out), 'matched')
