#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json

with open('astana_menus_selenium.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

parsed = sum(1 for r in data if r.get('menu_parsed', False))
print(f'Обработано: {parsed}/{len(data)}')

print('\nПоследние 5 ресторанов:')
for i, r in enumerate(data[-5:]):
    name = r.get('name', '?')
    parsed_status = r.get('menu_parsed', False)
    menu_count = len(r.get('menu', []))
    print(f'{i+1}. {name} - {parsed_status} ({menu_count} блюд)')

print('\nПервые 5 ресторанов:')
for i, r in enumerate(data[:5]):
    name = r.get('name', '?')
    parsed_status = r.get('menu_parsed', False)
    menu_count = len(r.get('menu', []))
    print(f'{i+1}. {name} - {parsed_status} ({menu_count} блюд)')
