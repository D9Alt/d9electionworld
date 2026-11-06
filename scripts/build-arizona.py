"""Generate Arizona from saved city zones, humans and cultural name pools."""
import collections
import json
import pathlib
import re
import runpy
import sys
import zlib

LEANS = {'Nogales':25,'Teec Nos Pos':25,'Flagstaff':30,'Prescott':68,'Tucson':35,
    'Red Rock':55,'Willcox':65,'Sedona':45,'Kayenta':25,'Sierra Vista':55,'Phoenix':45,
    'Lake Havasu City':72,'Safford':65,'Bisbee':35,'Kingman':70,'Williams':65,
    'Saint Johns':75,'Grand Canyon Village':40,'Holbrook':55,'Yuma':55,'Parker':60,
    'Winslow':45,'Bullhead City':70,'Page':55,'Tuba City':25,'Quartzsite':72,
    'Littlefield':75,'Havasupai':25,'Fredonia':70,'Mesa':58}

def culture_config(world):
    """Use saved human culture proportions and simple full-word onomastic pools."""
    labels = {}; pools = {}
    for culture in world['cultures']:
        label = 'Hispanic' if culture['name'] == 'Spanish' else culture['name']
        labels[culture['id']] = label
        def decode(value):
            template, _, raw = value.partition('|')
            return template, {part.split(':',1)[0]:part.split(':',1)[1].split() for part in raw.split(';') if ':' in part}
        template, unit = decode(culture['onomastics']['Unit'])
        matches = dict((gender,key) for key,gender in re.findall(r'(\d+)([MF])',template))
        _, family = decode(culture['onomastics']['Family'])
        family_template = culture['onomastics']['Family'].split('|')[0]
        last = family.get(family_template)
        if matches.get('M') in unit and matches.get('F') in unit and last:
            pools[label] = ([n.title() for n in unit[matches['M']]], [n.title() for n in unit[matches['F']]], [n.title() for n in last])
    counts = collections.defaultdict(collections.Counter)
    for actor in world['actors_data']:
        if actor.get('asset_id') == 'human' and actor.get('health',1)>0 and actor.get('culture') in labels:
            counts[actor.get('cityID')][labels[actor['culture']]] += 1
    weights = {city['name']:dict(counts[city['id']]) for city in world['cities'] if counts[city['id']]}
    return {'CITY_CULTURE_WEIGHTS':weights, 'CULTURAL_NAME_POOLS':pools}

if __name__ == '__main__':
    world = json.loads(zlib.decompress(pathlib.Path(sys.argv[1]).read_bytes()))
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME':'Arizona','WORLD_ID':'arizona','LEANS_OVERRIDE':LEANS,
        # Explicit game assumptions, not a purported official registration reference.
        'REFERENCE':(.30,.35,.35,.78,.85,[{'note':'Assigned Arizona game affiliation assumptions; not official registration counts. Local affiliation is smoothed and separate from voting preference.'}]),
        **culture_config(world)})