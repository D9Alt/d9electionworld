"""Optional cultural naming adapter; never changes election arithmetic or saves."""
import random

POOLS = {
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
    weights = getattr(sim, 'CITY_CULTURE_WEIGHTS', {}).get(city)
    if weights:
        labels = list(weights)
        return random.choices(labels, weights=[weights[c] for c in labels])[0]
    if world_id == 'pennsylvania' and sim.CITY_TO_STATE.get(city) == 'Amish Autonomous Region':
        return 'Pennsylvania Dutch'
    if world_id == 'louisiana' and city in ACADIAN_CITIES:
        return 'Acadian'
    if world_id == 'florida' and city in {'Hialeah', 'Miami', 'Homestead', 'Miramar'}:
        return 'Hispanic' if random.random() < .65 else 'Standard'
    return 'Standard'

def generate_name(sim, culture='Standard', city=None):
    pools = getattr(sim, 'CULTURAL_NAME_POOLS', {}).get(culture) or POOLS.get(culture)
    if not pools:
        import inspect
        generator = getattr(sim, '_original_name_generator', sim.generate_unique_name)
        return generator(city) if len(inspect.signature(generator).parameters) else generator()
    gender = random.choice(['Male', 'Female'])
    for _ in range(10000):
        first = random.choice(pools[0] if gender == 'Male' else pools[1])
        last = random.choice(pools[2])
        name = first + ' ' + last
        if name not in sim.history.get('politicians', {}):
            return name, gender
    return name + ' ' + str(random.randint(100000, 999999)), gender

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
        sim.generate_unique_name = lambda *a, **k: generate_name(sim, culture, city)
        try:
            result = original(*bound.args, **bound.kwargs)
            result['culture'] = culture
            return result
        finally:
            sim.generate_unique_name = saved
    sim.generate_candidate = candidate
    sim._culture_installed = True