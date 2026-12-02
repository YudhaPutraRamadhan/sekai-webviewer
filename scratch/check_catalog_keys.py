with open('web_viewer/index.html', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'const characterExpressionCatalog = (\{[\s\S]*?\n\s*\});', text)
if m:
    catalog_str = m.group(1)
    # let's find all character keys
    keys = re.findall(r'\"([a-zA-Z0-9_]+)\":\s*\{', catalog_str)
    print("Existing catalog keys in index.html:", keys)
else:
    print("Catalog not found")
