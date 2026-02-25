import json
import os

# Backup current progress
with open('almaty_menus_progress.json', encoding='utf-8') as f:
    data = json.load(f)

backup_file = 'almaty_all_progress.json'
with open(backup_file, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Backup saved to: {backup_file}")
print(f"Total restaurants: {len(data)}")
print(f"With menu: {len([r for r in data if len(r.get('menu', [])) > 0])}")
print(f"Total dishes: {sum(len(r.get('menu', [])) for r in data)}")
