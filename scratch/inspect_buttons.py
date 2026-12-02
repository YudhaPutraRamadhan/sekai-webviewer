with open('web_viewer/index.html', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(370, 435):
    print(f'{i+1}: {lines[i]}', end='')
