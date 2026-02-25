import httpx
import json

response = httpx.get(
    'https://catalog.api.2gis.com/3.0/items',
    params={
        'key': 'f405caee-425c-48c4-8b7d-d18128b938f0',
        'q': 'кафе',
        'location': '76.945465,43.238293',
        'radius': 5000,
        'type': 'branch',
        'page_size': 10,
        'fields': 'items.point,items.contact_groups'
    }
)

print(f'Status: {response.status_code}')
data = response.json()
print(f'Total: {data["result"]["total"]}')
print(f'Items: {len(data["result"]["items"])}')
print(f'\nFirst item:')
print(json.dumps(data["result"]["items"][0], indent=2, ensure_ascii=False))
