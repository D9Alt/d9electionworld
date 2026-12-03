"""Optional cultural naming adapter; never changes election arithmetic or saves."""
import random
import re

POOLS = {
    'Ojibwe': (
        ['Joseph', 'Michael', 'Daniel', 'Thomas', 'James', 'Louis'],
        ['Marie', 'Anna', 'Elizabeth', 'Mary', 'Sarah', 'Rose'],
        ['Peltier', 'Desjarlais', 'LaFromboise', 'Lafountain', 'Azure', 'Courchene', 'Davis', 'Belgarde']),
    'Lakota': (
        ['David', 'John', 'Joseph', 'Michael', 'Samuel', 'Thomas'],
        ['Mary', 'Anna', 'Sarah', 'Elizabeth', 'Rose', 'Lucy'],
        ['Iron Cloud', 'Red Cloud', 'Two Bulls', 'Black Bear', 'Brave', 'Hawk', 'White Eagle', 'Little Bear']),
    'Gullah': (
        ['Isaiah', 'Elijah', 'Joseph', 'Samuel', 'Benjamin', 'Abraham', 'Moses', 'James'],
        ['Sarah', 'Ruth', 'Esther', 'Mary', 'Rebecca', 'Hannah', 'Anna', 'Grace'],
        ['Smalls', 'Green', 'Brown', 'Singleton', 'Heyward', 'Gadsden', 'Pinckney', 'Jenkins', 'Middleton', 'Frasier']),
    'German': (
        ['Johann', 'Heinrich', 'Friedrich', 'Karl', 'Wilhelm', 'Otto', 'Lukas', 'Matthias'],
        ['Anna', 'Frieda', 'Greta', 'Klara', 'Helene', 'Johanna', 'Lena', 'Elisabeth'],
        ['Schmidt', 'Müller', 'Schneider', 'Fischer', 'Weber', 'Wagner', 'Becker', 'Hoffmann', 'Klein', 'Bauer']),
    'Norwegian': (
        ['Lars', 'Erik', 'Ole', 'Anders', 'Nils', 'Bjørn', 'Sven', 'Magnus'],
        ['Ingrid', 'Astrid', 'Sigrid', 'Kari', 'Solveig', 'Liv', 'Anne', 'Hilde'],
        ['Hansen', 'Johansen', 'Olsen', 'Larsen', 'Andersen', 'Nilsen', 'Berg', 'Haugen', 'Dahl', 'Solberg']),
    'Iñupiat': (
        ['John', 'William', 'Noah', 'Samuel', 'David', 'George'],
        ['Mary', 'Anna', 'Alice', 'Lucy', 'Martha', 'Sarah'],
        ['Nageak', 'Nukapigak', 'Itta', 'Ahmaogak', 'Aqpik', 'Harcharek', 'Anungazuk', 'Eningowuk']),
    'Yup’ik': (
        ['Peter', 'Andrew', 'Paul', 'Joseph', 'James', 'Michael'],
        ['Elizabeth', 'Agnes', 'Mary', 'Anna', 'Martha', 'Lucy'],
        ['John', 'Charlie', 'Wassilie', 'Chikoyak', 'Angaiak', 'Bunyan', 'Alstrom', 'Nicholai']),
    'Alutiiq': (
        ['Nicholas', 'Peter', 'Alex', 'Andrew', 'John', 'Sergei'],
        ['Anna', 'Maria', 'Olga', 'Nina', 'Elizabeth', 'Mary'],
        ['Panamaroff', 'Chya', 'Hansen', 'Naumoff', 'Haakanson', 'Mishak', 'Katelnikoff', 'Peterson']),
    'Tlingit': (
        ['Walter', 'William', 'David', 'Louis', 'Richard', 'Paul'],
        ['Elizabeth', 'Nora', 'Mary', 'Alice', 'Anna', 'Florence'],
        ['Peratrovich', 'Paul', 'Hope', 'Isaacs', 'Marks', 'Dauenhauer', 'Williams', 'James']),
    'Dena Athabascan': (
        ['David', 'Peter', 'John', 'Walter', 'James', 'William'],
        ['Katie', 'Mary', 'Anna', 'Sarah', 'Lucy', 'Ruth'],
        ['Demientieff', 'Wright', 'Charlie', 'Peter', 'Alexander', 'Brower', 'Albert', 'Frank']),
    'Acadian': (
        ['Jean', 'Étienne', 'Louis', 'Pierre', 'Luc', 'André', 'René', 'Antoine', 'Marcel', 'François'],
        ['Marie', 'Élise', 'Anne', 'Claire', 'Cécile', 'Jeanne', 'Lucie', 'Marguerite', 'Thérèse', 'Amélie'],
        ['Boudreaux', 'Thibodeaux', 'Landry', 'Broussard', 'Guidry', 'LeBlanc', 'Hebert', 'Fontenot', 'Comeaux', 'Trahan']),
    'Pennsylvania Dutch': (
        ['Amos', 'Eli', 'Samuel', 'Jacob', 'Isaac', 'Levi', 'Jonas', 'Moses', 'Daniel', 'Abraham', 'Benjamin', 'Ezra'],
        ['Anna', 'Mary', 'Sarah', 'Rebecca', 'Esther', 'Ruth', 'Hannah', 'Lydia', 'Susanna', 'Barbara', 'Fannie', 'Naomi'],
        ['Stoltzfus', 'Beiler', 'Yoder', 'Lapp', 'Esh', 'Glick', 'Fisher', 'King', 'Miller', 'Zook', 'Kauffman', 'Hostetler']),
    'Hispanic': (
        ['José', 'Juan', 'Miguel', 'Alejandro', 'Carlos', 'Diego', 'Luis', 'Javier', 'Mateo', 'Andrés', 'Rafael', 'Santiago'],
        ['María', 'Ana', 'Sofía', 'Isabel', 'Lucía', 'Camila', 'Elena', 'Valentina', 'Gabriela', 'Carmen', 'Daniela', 'Alejandra'],
        ['García', 'Rodríguez', 'Martínez', 'Hernández', 'López', 'González', 'Pérez', 'Sánchez', 'Ramírez', 'Torres', 'Flores', 'Rivera']),
}
ACADIAN_CITIES = {'Lafayette', 'New Iberia', 'Opelousas', 'Ville Platte', 'Lake Charles', 'Sulphur'}

def infer_culture(sim, world_id, city):
    import unicodedata
    state = sim.CITY_TO_STATE.get(city, '')
    normalized = unicodedata.normalize('NFKD', state).encode('ascii', 'ignore').decode().lower()
    if world_id == 'south-carolina' and normalized == 'gullah':
        return 'Gullah'
    if world_id == 'north-dakota':
        if city == 'Rolla':
            return 'Ojibwe'
        if city == 'Fort Yates':
            return 'Lakota'
        if normalized in {'badlands', 'ostprarie', 'westprarie', 'ostprairie', 'westprairie'}:
            return 'German'
        if normalized == 'red river valley':
            return 'Norwegian'
    if world_id == 'alaska':
        if city in {'Utqiagvik', 'Noatak', 'Kobuk', 'Cape Espenberg', 'Candle', 'York', 'Nome', 'Prudhoe Bay'}:
            return 'Iñupiat'
        if city in {'Bethel', 'Dillingham', 'St. Michael', 'Gambell'}:
            return 'Yup’ik'
        if city in {'Kodiak', 'Port Heiden', 'Cold Bay'}:
            return 'Alutiiq'
        if city in {'Juneau', 'Sitka', 'Ketchikan'}:
            return 'Tlingit'
        if city in {'Fort Yukon', 'Tanana', 'Galena', 'Bettles', 'Tok', 'Lake Minchumina', 'Lime Village'}:
            return 'Dena Athabascan'
    weights = getattr(sim, 'CITY_CULTURE_WEIGHTS', {}).get(city)
    if weights:
        labels = list(weights)
        return random.choices(labels, weights=[weights[c] for c in labels])[0]
    if world_id == 'pennsylvania' and sim.CITY_TO_STATE.get(city) == 'Amish Autonomous Region':
        return 'Pennsylvania Dutch'
    if world_id == 'maine' and sim.CITY_TO_STATE.get(city) == 'Aroostook':
        return 'Acadian'
    if world_id == 'louisiana' and city in ACADIAN_CITIES:
        return 'Acadian'
    if world_id == 'florida' and city in {'Hialeah', 'Miami', 'Homestead', 'Miramar'}:
        return 'Hispanic' if random.random() < .65 else 'Standard'
    return 'Standard'

def generate_name(sim, culture='Standard', city=None, preserve_original=False):
    pools = getattr(sim, 'CULTURAL_NAME_POOLS', {}).get(culture) or POOLS.get(culture)
    if not pools:
        import inspect
        generator = getattr(sim, '_original_name_generator', sim.generate_unique_name)
        generated = generator(city) if len(inspect.signature(generator).parameters) else generator()
        if preserve_original:
            return generated
        name, gender = generated
        cleaned = re.sub(r'\s*\d+$', '', name).strip()
        if cleaned and cleaned != 'Politician' and cleaned not in sim.history.get('politicians', {}):
            return cleaned, gender
        firsts = getattr(sim, 'MALE_NAMES', ['James', 'William', 'John']) if gender == 'Male' else getattr(sim, 'FEMALE_NAMES', ['Mary', 'Anna', 'Sarah'])
        lasts = getattr(sim, 'LAST_NAMES', ['Smith', 'Brown', 'Williams'])
        for _ in range(10000):
            name = ' '.join([random.choice(firsts), random.choice(firsts), random.choice(lasts)])
            if name not in sim.history.get('politicians', {}):
                return name, gender
        raise ValueError('Name pool exhausted; expand cultural names rather than adding numbers')
    gender = random.choice(['Male', 'Female'])
    for _ in range(10000):
        first = random.choice(pools[0] if gender == 'Male' else pools[1])
        last = random.choice(pools[2])
        name = first + ' ' + last if _ < 200 else first + ' ' + random.choice(pools[0] if gender == 'Male' else pools[1]) + ' ' + last
        if name not in sim.history.get('politicians', {}):
            return name, gender
    raise ValueError('Cultural name pool exhausted; expand names rather than adding numbers')

def install(sim, world_id):
    """Wrap candidate creation so even legacy generators know the hometown."""
    if getattr(sim, '_culture_installed', False):
        return
    import inspect
    original = sim.generate_candidate
    signature = inspect.signature(original)
    sim._original_name_generator = sim.generate_unique_name
    def candidate(*args, **kwargs):
        bound = signature.bind(*args, **kwargs)
        city = bound.arguments.get('home_city')
        state = bound.arguments.get('home_state')
        if city is None:
            if state:
                city = random.choice(list(sim.CITY_DATA[state]))
            else:
                city, state = sim.random_city_state()
            bound.arguments['home_city'] = city
            bound.arguments['home_state'] = state
        culture = infer_culture(sim, world_id, city)
        saved = sim.generate_unique_name
        sim.generate_unique_name = lambda *a, **k: generate_name(sim, culture, city, world_id == 'norcal')
        try:
            result = original(*bound.args, **bound.kwargs)
            result['culture'] = culture
            if world_id != 'norcal':
                import demographics
                traits = demographics.profile(world_id, result['name'], city)
                if traits:
                    result.update(traits)
                    if culture == 'Standard' and traits['demographic_group'] in {'Hispanic', 'Navajo'}:
                        culture = traits['demographic_group']
                        result['name'], result['gender'] = generate_name(sim, culture, city)
                        result['culture'] = culture
            return result
        finally:
            sim.generate_unique_name = saved
    sim.generate_candidate = candidate
    sim._culture_installed = True