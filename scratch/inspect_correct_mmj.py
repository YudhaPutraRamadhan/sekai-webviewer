import json

with open("scratch/mmj_match_correct_y.json", "r", encoding="utf-8") as f:
    d = json.load(f)

print("Minori eyes:")
for k, v in d['Minori_Hanasato']['eyes'].items():
    print(f"  {k}: x={v['x']}, y={v['y']} (r={v['r']}, c={v['c']})")

print("\nMinori mouths:")
for k, v in d['Minori_Hanasato']['mouths'].items():
    print(f"  {k}: x={v['x']}, y={v['y']} (r={v['r']}, c={v['c']})")
