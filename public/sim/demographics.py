"""Sourced proportions and fictional-world rules; identity-seeded simulated traits."""
import json
from pathlib import Path

_path = Path(__file__).with_name('demographic_data.json')
if not _path.exists():
    _path = Path(__file__).resolve().parents[1]/'data/demographic-references.json'
REFERENCES = json.loads(_path.read_text())


def identity_draw(world_id, city, name):
    value = 2166136261
    for byte in f'{world_id}|{city}|{name}'.encode('utf-8'):
        value = ((value ^ byte)*16777619) & 0xffffffff
    return value / 4294967296


def profile(world_id, name, city):
    reference = REFERENCES.get(world_id, {}).get(city)
    if not reference:
        return None
    draw = identity_draw(world_id, city, name)
    cumulative = 0
    selected = reference['categories'][-1]
    for category in reference['categories']:
        cumulative += category['share']
        if draw < cumulative:
            selected = category
            break
    return {'demographic_group': selected['group'], 'race': selected['race'],
            'ethnicity': selected['ethnicity'], 'demographic_model': 'world rule' if reference['scope']=='world rule' else 'ACS 2020–2024 modeled'}