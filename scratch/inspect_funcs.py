with open('web_viewer/index.html', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(375, 421):
    print(f'{i+1}: {lines[i]}', end='')
