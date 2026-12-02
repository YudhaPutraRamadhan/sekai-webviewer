with open('web_viewer/index.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if '"Kanade_Yoisaki": {' in l:
        for j in range(i, i+35):
            print(f'{j+1}: {lines[j]}', end='')
        break
