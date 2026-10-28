#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Indiana Property & Wealth Builder  (for the Republic of Indiana simulator)
==========================================================================

Same system as the NorCal builder, rebuilt for the Indiana WorldBox world.

This is NOT an election simulator.  It never runs, re-runs or alters any election.
It only reads the existing biography JSON (Indiana.json) and ADDS data to it:

  For every politician (living AND dead, everywhere they appear in the JSON):
    * net_worth            (usually high, higher for successful politicians, always random)
    * salary               (per-office schedule modelled on real pay - see SALARIES)
    * birth                (birth city, usually a city WITH a hospital in the SAME region)
    * residence            (a unique house: address, stories, sq ft, bed/bath, plot, estate size ...)

  And a top-level "property_registry" holding, for all 30 cities:
    * every house (owner, year built, sq ft, plot, construction, assessed value, written description)
    * every business, school, fire/police, library, church, hospital, university, government building
    * the street network and every address.

  Plus (optional) one SVG street map per city built from Indiana_Cities.svg.

Buildings are generated ONCE (deterministically from the seed) and then kept in the JSON's property_registry:
later runs never rebuild or move them.  Each run only (a) refreshes wealth / salary / birth data,
(b) gives every politician without a home an UNOCCUPIED home in their home city,
(c) frees the homes of politicians who died, and (d) builds one more house only if a city has no free home.

Hard guarantees (checked every run, the run aborts if any fails):
    1. One house is never the home of two politicians at the same time.
    2. Every politician has exactly one house, located in their home_city.
    3. Household sizes in every city sum to the city's WorldBox population.

Usage (normally called by Indiana_Simulator.py after every election cycle):
    python indiana_property_builder.py --json Indiana.json --svg Indiana_Cities.svg \
        --simulator Indiana_Simulator.py --out-maps city_maps
"""
import argparse, ast, html, json, math, os, random, re, sys, time, zlib
from collections import defaultdict, Counter

CURRENT_YEAR = 2026
CURRENT_DATE = "2026-11-04"
REGISTRY_VERSION = 1
SCHEMA_SEED = 2026

def set_year(y):
    """the simulator advances the year every cycle; everything in this module is relative to it"""
    global CURRENT_YEAR, CURRENT_DATE
    CURRENT_YEAR = int(y); CURRENT_DATE = f"{CURRENT_YEAR}-11-04"

CELL_M = 100.0                 # one SVG cell (= one WorldBox 8x8-tile zone) is 1 hectare: 100 m x 100 m
MAP_W_CELLS, MAP_H_CELLS = 48, 88

# --------------------------------------------------------------------------------------------
# ASSUMPTIONS YOU CAN EDIT
# --------------------------------------------------------------------------------------------
# Annual salary by office, modelled on REAL current pay: U.S. House & Senate $174,000; Governor of Indiana about $161,000;
# Vice President about $285,000; President $400,000.  Constant dollars are used for every era (no inflation).
SALARIES = {"Representative": 174_000, "Senator": 174_000, "Governor": 161_000, "Vice President": 285_000, "President": 400_000}
OFFICE_RANK = {"Representative": 1, "Senator": 2, "Governor": 3, "Vice President": 4, "President": 5}
REPUBLIC_AVG_INCOME = 62_000     # typical full-time Hoosier professional income (state mean earnings); scaled by each city's income factor

# Indiana flat income tax (3.0% state + typical county rate).  Counties set their own local rate, so regions differ slightly.
STATE_TAX = {'South Michigan': 0.045, 'Ohio Valley': 0.047, 'Hoosier': 0.048, 'White River': 0.046, 'Wabash': 0.047, 'Notre Dame de Indiana': 0.045}
# Regional capitals = the capital city of each WorldBox kingdom
STATE_CAPITAL = {'South Michigan': 'Michigan City', 'Ohio Valley': 'Evansville', 'Hoosier': 'Muncie', 'White River': 'Martinsville', 'Wabash': 'Indianapolis', 'Notre Dame de Indiana': 'South Bend'}
FEDERAL_CAPITAL_CITY = "Indianapolis"      # seat of the Republic (Statehouse / Governor's Residence on Meridian Street)

CAREER_MULT = {"Scientist": 1.15, "Policeman": .75, "Army Officer": .95, "Agricultural Scientist": 1.0,
               "Firefighter": .70, "Soldier": .60, "Economist": 1.3, "Farmer": .8, "Business Owner": 1.9,
               "Lumberjack": .7, "Journalist": .85, "Computer Scientist": 1.5, "Architect": 1.25,
               "Accountant": 1.1, "Biologist": 1.0, "Lawyer": 1.8, "Historian": .85, "Artist": .8,
               "Psychologist": 1.1, "Engineer": 1.3, "Doctor": 2.2, "Business Manager": 1.5,
               "Chemist": 1.15, "Mathematician": 1.1, "Teacher": .7, "Professor": 1.0, "Researcher": 1.0}

# Real-world basis for every city (WorldBox population/area; real founding year, coordinates, elevation, county, per-capita
# income and median home value are approximate ACS / Census figures).  pop = WorldBox population; area_ha = WorldBox zones (1 ha each).
CITY_DATA = json.loads(r'''{"Michigan City":{"state":"South Michigan","county":"LaPorte","area_ha":101,"pop":331,"founded":1832,"lat":41.7075,"lon":-86.895,"elev":600,"income":31000,"home":215000,"religion":{"baptist":93,"catholic":132,"presbyterian":106,"attendance":36},"registration":{"republicans":100,"democrats":142,"independents":89},"basis":{"trump_pct_2024_county":56.09,"harris_pct_2024_county":41.99,"city_lean_swing_pts":16},"hospital":"Franciscan Health Michigan City"},"Gary":{"state":"South Michigan","county":"Lake","area_ha":144,"pop":513,"founded":1906,"lat":41.5934,"lon":-87.3464,"elev":600,"income":24500,"home":95000,"religion":{"baptist":236,"catholic":174,"presbyterian":103,"attendance":39},"registration":{"republicans":47,"democrats":343,"independents":123},"basis":{"trump_pct_2024_county":46.3,"harris_pct_2024_county":51.92,"city_lean_swing_pts":35},"hospital":"Methodist Hospitals Northlake Campus","university":"Indiana University Northwest"},"Valparaiso":{"state":"South Michigan","county":"Porter","area_ha":114,"pop":294,"founded":1836,"lat":41.4731,"lon":-87.0611,"elev":780,"income":37500,"home":290000,"religion":{"baptist":76,"catholic":109,"presbyterian":109,"attendance":38},"registration":{"republicans":105,"democrats":104,"independents":85},"basis":{"trump_pct_2024_county":54.27,"harris_pct_2024_county":43.8,"city_lean_swing_pts":5},"hospital":"Northwest Health - Porter","university":"Valparaiso University"},"West Lafayette":{"state":"South Michigan","county":"Tippecanoe","area_ha":117,"pop":448,"founded":1866,"lat":40.4259,"lon":-86.9081,"elev":700,"income":22000,"home":285000,"religion":{"baptist":143,"catholic":148,"presbyterian":157,"attendance":33},"registration":{"republicans":98,"democrats":198,"independents":152},"basis":{"trump_pct_2024_county":48.79,"harris_pct_2024_county":48.64,"city_lean_swing_pts":17},"university":"Purdue University"},"Plymouth":{"state":"South Michigan","county":"Marshall","area_ha":114,"pop":490,"founded":1834,"lat":41.3437,"lon":-86.3097,"elev":800,"income":28500,"home":200000,"religion":{"baptist":186,"catholic":137,"presbyterian":167,"attendance":42},"registration":{"republicans":255,"democrats":103,"independents":132},"basis":{"trump_pct_2024_county":70.54,"harris_pct_2024_county":27.3,"city_lean_swing_pts":1},"hospital":"Saint Joseph Health System - Plymouth"},"Warsaw":{"state":"Notre Dame de Indiana","county":"Kosciusko","area_ha":96,"pop":487,"founded":1836,"lat":41.2381,"lon":-85.853,"elev":820,"income":33500,"home":250000,"religion":{"baptist":302,"catholic":49,"presbyterian":136,"attendance":48},"registration":{"republicans":269,"democrats":87,"independents":131},"basis":{"trump_pct_2024_county":74.88,"harris_pct_2024_county":22.84,"city_lean_swing_pts":1},"hospital":"Kosciusko Community Hospital"},"South Bend":{"state":"Notre Dame de Indiana","county":"St. Joseph","area_ha":92,"pop":372,"founded":1820,"lat":41.6764,"lon":-86.252,"elev":710,"income":29500,"home":180000,"religion":{"baptist":93,"catholic":205,"presbyterian":74,"attendance":38},"registration":{"republicans":96,"democrats":168,"independents":108},"basis":{"trump_pct_2024_county":48.35,"harris_pct_2024_county":49.82,"city_lean_swing_pts":13},"hospital":"Memorial Hospital of South Bend","university":"University of Notre Dame"},"Auburn":{"state":"Notre Dame de Indiana","county":"DeKalb","area_ha":138,"pop":496,"founded":1836,"lat":41.367,"lon":-85.0586,"elev":880,"income":31500,"home":210000,"religion":{"baptist":198,"catholic":69,"presbyterian":229,"attendance":44},"registration":{"republicans":264,"democrats":98,"independents":134},"basis":{"trump_pct_2024_county":72.5,"harris_pct_2024_county":25.54,"city_lean_swing_pts":1},"hospital":"Parkview DeKalb Hospital"},"Fort Wayne":{"state":"Hoosier","county":"Allen","area_ha":258,"pop":764,"founded":1794,"lat":41.0793,"lon":-85.1394,"elev":790,"income":33500,"home":215000,"religion":{"baptist":252,"catholic":252,"presbyterian":260,"attendance":40},"registration":{"republicans":262,"democrats":280,"independents":222},"basis":{"trump_pct_2024_county":55.17,"harris_pct_2024_county":42.75,"city_lean_swing_pts":8},"hospital":"Parkview Regional Medical Center","university":"Purdue University Fort Wayne"},"Lafayette":{"state":"Wabash","county":"Tippecanoe","area_ha":75,"pop":270,"founded":1825,"lat":40.4167,"lon":-86.8753,"elev":600,"income":29500,"home":225000,"religion":{"baptist":86,"catholic":100,"presbyterian":84,"attendance":38},"registration":{"republicans":85,"democrats":104,"independents":81},"basis":{"trump_pct_2024_county":48.79,"harris_pct_2024_county":48.64,"city_lean_swing_pts":5},"hospital":"Franciscan Health Lafayette Central"},"Indianapolis":{"state":"Wabash","county":"Marion","area_ha":278,"pop":1186,"founded":1821,"lat":39.7684,"lon":-86.1581,"elev":715,"income":36500,"home":235000,"religion":{"baptist":522,"catholic":356,"presbyterian":308,"attendance":36},"registration":{"republicans":307,"democrats":547,"independents":332},"basis":{"trump_pct_2024_county":35.08,"harris_pct_2024_county":62.57,"city_lean_swing_pts":0},"hospital":"IU Health Methodist Hospital","university":"Butler University / IU Indianapolis"},"Bluffton":{"state":"Hoosier","county":"Wells","area_ha":135,"pop":664,"founded":1838,"lat":40.7387,"lon":-85.1717,"elev":820,"income":31500,"home":210000,"religion":{"baptist":332,"catholic":66,"presbyterian":266,"attendance":46},"registration":{"republicans":391,"democrats":107,"independents":166},"basis":{"trump_pct_2024_county":77.86,"harris_pct_2024_county":20.16,"city_lean_swing_pts":1},"hospital":"Bluffton Regional Medical Center"},"Crawfordsville":{"state":"Wabash","county":"Montgomery","area_ha":93,"pop":361,"founded":1823,"lat":40.0412,"lon":-86.8745,"elev":760,"income":31500,"home":190000,"religion":{"baptist":162,"catholic":43,"presbyterian":156,"attendance":44},"registration":{"republicans":189,"democrats":75,"independents":97},"basis":{"trump_pct_2024_county":72.91,"harris_pct_2024_county":24.86,"city_lean_swing_pts":3},"hospital":"Franciscan Health Crawfordsville","university":"Wabash College"},"Kokomo":{"state":"Wabash","county":"Howard","area_ha":93,"pop":120,"founded":1844,"lat":40.4864,"lon":-86.1336,"elev":840,"income":30500,"home":150000,"religion":{"baptist":66,"catholic":18,"presbyterian":36,"attendance":42},"registration":{"republicans":55,"democrats":33,"independents":32},"basis":{"trump_pct_2024_county":66.51,"harris_pct_2024_county":31.36,"city_lean_swing_pts":6},"hospital":"Community Howard Regional Health","university":"Indiana University Kokomo"},"Terre Haute":{"state":"Wabash","county":"Vigo","area_ha":59,"pop":183,"founded":1816,"lat":39.4667,"lon":-87.4139,"elev":500,"income":25500,"home":130000,"religion":{"baptist":73,"catholic":64,"presbyterian":46,"attendance":38},"registration":{"republicans":65,"democrats":61,"independents":57},"basis":{"trump_pct_2024_county":57.87,"harris_pct_2024_county":39.83,"city_lean_swing_pts":8},"hospital":"Union Hospital","university":"Indiana State University / Rose-Hulman"},"Rockville":{"state":"Wabash","county":"Parke","area_ha":61,"pop":147,"founded":1824,"lat":39.7645,"lon":-87.2306,"elev":700,"income":28500,"home":155000,"religion":{"baptist":59,"catholic":12,"presbyterian":76,"attendance":45},"registration":{"republicans":88,"democrats":24,"independents":35},"basis":{"trump_pct_2024_county":77.52,"harris_pct_2024_county":20.6,"city_lean_swing_pts":0}},"Greenfield":{"state":"Hoosier","county":"Hancock","area_ha":50,"pop":159,"founded":1828,"lat":39.7851,"lon":-85.7694,"elev":870,"income":36500,"home":290000,"religion":{"baptist":72,"catholic":27,"presbyterian":60,"attendance":40},"registration":{"republicans":77,"democrats":39,"independents":43},"basis":{"trump_pct_2024_county":65.69,"harris_pct_2024_county":32.1,"city_lean_swing_pts":1},"hospital":"Hancock Regional Hospital"},"Martinsville":{"state":"White River","county":"Morgan","area_ha":183,"pop":619,"founded":1822,"lat":39.4278,"lon":-86.4283,"elev":640,"income":31500,"home":270000,"religion":{"baptist":334,"catholic":62,"presbyterian":223,"attendance":44},"registration":{"republicans":356,"democrats":102,"independents":161},"basis":{"trump_pct_2024_county":76.12,"harris_pct_2024_county":21.92,"city_lean_swing_pts":0},"hospital":"Morgan Hospital"},"Franklin":{"state":"White River","county":"Johnson","area_ha":138,"pop":485,"founded":1823,"lat":39.4806,"lon":-86.0553,"elev":700,"income":34500,"home":285000,"religion":{"baptist":242,"catholic":63,"presbyterian":180,"attendance":42},"registration":{"republicans":232,"democrats":122,"independents":131},"basis":{"trump_pct_2024_county":66.09,"harris_pct_2024_county":31.87,"city_lean_swing_pts":2},"hospital":"Johnson Memorial Hospital","university":"Franklin College"},"New Castle":{"state":"Hoosier","county":"Henry","area_ha":85,"pop":340,"founded":1823,"lat":39.9289,"lon":-85.3708,"elev":1070,"income":26500,"home":125000,"religion":{"baptist":187,"catholic":24,"presbyterian":129,"attendance":43},"registration":{"republicans":184,"democrats":71,"independents":85},"basis":{"trump_pct_2024_county":72.76,"harris_pct_2024_county":25.21,"city_lean_swing_pts":2},"hospital":"Henry Community Health"},"Clinton":{"state":"Wabash","county":"Vermillion","area_ha":55,"pop":199,"founded":1828,"lat":39.6561,"lon":-87.3978,"elev":500,"income":27500,"home":110000,"religion":{"baptist":80,"catholic":64,"presbyterian":55,"attendance":40},"registration":{"republicans":106,"democrats":43,"independents":50},"basis":{"trump_pct_2024_county":71.21,"harris_pct_2024_county":26.53,"city_lean_swing_pts":2},"hospital":"Union Hospital Clinton"},"Connersville":{"state":"White River","county":"Fayette","area_ha":120,"pop":446,"founded":1813,"lat":39.6409,"lon":-85.1411,"elev":850,"income":25500,"home":115000,"religion":{"baptist":277,"catholic":54,"presbyterian":115,"attendance":41},"registration":{"republicans":259,"democrats":75,"independents":112},"basis":{"trump_pct_2024_county":77.32,"harris_pct_2024_county":21.13,"city_lean_swing_pts":1},"hospital":"Fayette Regional Health System"},"Bloomington":{"state":"White River","county":"Monroe","area_ha":106,"pop":294,"founded":1818,"lat":39.1653,"lon":-86.5264,"elev":800,"income":29500,"home":330000,"religion":{"baptist":82,"catholic":88,"presbyterian":124,"attendance":30},"registration":{"republicans":53,"democrats":141,"independents":100},"basis":{"trump_pct_2024_county":35.24,"harris_pct_2024_county":62.44,"city_lean_swing_pts":9},"hospital":"IU Health Bloomington Hospital","university":"Indiana University Bloomington"},"Vincennes":{"state":"Ohio Valley","county":"Knox","area_ha":123,"pop":458,"founded":1732,"lat":38.6773,"lon":-87.5286,"elev":440,"income":26500,"home":120000,"religion":{"baptist":183,"catholic":174,"presbyterian":101,"attendance":40},"registration":{"republicans":246,"democrats":88,"independents":124},"basis":{"trump_pct_2024_county":74.3,"harris_pct_2024_county":23.97,"city_lean_swing_pts":2},"hospital":"Good Samaritan Hospital","university":"Vincennes University"},"Muncie":{"state":"Hoosier","county":"Delaware","area_ha":111,"pop":586,"founded":1827,"lat":40.1934,"lon":-85.3864,"elev":940,"income":24500,"home":140000,"religion":{"baptist":281,"catholic":117,"presbyterian":188,"attendance":36},"registration":{"republicans":198,"democrats":206,"independents":182},"basis":{"trump_pct_2024_county":56.81,"harris_pct_2024_county":41.08,"city_lean_swing_pts":9},"hospital":"IU Health Ball Memorial Hospital","university":"Ball State University"},"Columbus":{"state":"White River","county":"Bartholomew","area_ha":54,"pop":145,"founded":1821,"lat":39.2014,"lon":-85.9214,"elev":650,"income":38500,"home":270000,"religion":{"baptist":61,"catholic":29,"presbyterian":55,"attendance":38},"registration":{"republicans":65,"democrats":41,"independents":39},"basis":{"trump_pct_2024_county":62.44,"harris_pct_2024_county":35.19,"city_lean_swing_pts":3},"hospital":"Columbus Regional Hospital","university":"IUPUC / Ivy Tech"},"Madison":{"state":"Ohio Valley","county":"Jefferson","area_ha":115,"pop":259,"founded":1809,"lat":38.7359,"lon":-85.38,"elev":460,"income":29500,"home":180000,"religion":{"baptist":119,"catholic":62,"presbyterian":78,"attendance":39},"registration":{"republicans":122,"democrats":67,"independents":70},"basis":{"trump_pct_2024_county":66.97,"harris_pct_2024_county":30.94,"city_lean_swing_pts":4},"hospital":"King's Daughters' Health"},"Seymour":{"state":"Ohio Valley","county":"Jackson","area_ha":65,"pop":348,"founded":1852,"lat":38.9592,"lon":-85.8903,"elev":600,"income":29500,"home":210000,"religion":{"baptist":181,"catholic":49,"presbyterian":118,"attendance":41},"registration":{"republicans":201,"democrats":60,"independents":87},"basis":{"trump_pct_2024_county":76.78,"harris_pct_2024_county":21.52,"city_lean_swing_pts":1},"hospital":"Schneck Medical Center"},"Evansville":{"state":"Ohio Valley","county":"Vanderburgh","area_ha":182,"pop":654,"founded":1812,"lat":37.9716,"lon":-87.5711,"elev":390,"income":30500,"home":170000,"religion":{"baptist":249,"catholic":196,"presbyterian":209,"attendance":37},"registration":{"republicans":220,"democrats":244,"independents":190},"basis":{"trump_pct_2024_county":55.61,"harris_pct_2024_county":42.97,"city_lean_swing_pts":9},"hospital":"Deaconess Midtown Hospital","university":"University of Evansville"},"Bedford":{"state":"Ohio Valley","county":"Lawrence","area_ha":113,"pop":349,"founded":1826,"lat":38.8611,"lon":-86.4872,"elev":700,"income":27500,"home":155000,"religion":{"baptist":216,"catholic":35,"presbyterian":98,"attendance":43},"registration":{"republicans":196,"democrats":66,"independents":87},"basis":{"trump_pct_2024_county":74.6,"harris_pct_2024_county":23.61,"city_lean_swing_pts":1},"hospital":"IU Health Bedford Hospital"}}''')
ALL_CITIES = list(CITY_DATA)
STATES = []
for _c in ALL_CITIES:
    if CITY_DATA[_c]["state"] not in STATES: STATES.append(CITY_DATA[_c]["state"])

def city_code(name):
    parts = name.replace(".", "").split()
    if len(parts) == 1: return parts[0][:3].upper()
    return "".join(p[0] for p in parts).upper()[:4]
CODES = {}
for _c in ALL_CITIES:
    code = city_code(_c)
    while code in CODES.values(): code += "X"
    CODES[_c] = code

STATE_AVG_PER_CAPITA = sum(CITY_DATA[c]["income"] * CITY_DATA[c]["pop"] for c in ALL_CITIES) / sum(CITY_DATA[c]["pop"] for c in ALL_CITIES)
def income_factor(city): return CITY_DATA[city]["income"] / STATE_AVG_PER_CAPITA
def money(n): return f"${n:,.0f}"
def seeded(*parts): return random.Random(zlib.crc32("|".join(str(p) for p in parts).encode()))
def cities_in_state(state): return [c for c in ALL_CITIES if CITY_DATA[c]["state"] == state]
def city_distance(a, b):
    A, B = CITY_DATA[a], CITY_DATA[b]
    return math.hypot((A["lat"] - B["lat"]) * 1.4, A["lon"] - B["lon"])

# --------------------------------------------------------------------------------------------
# name pools (read from the simulator without running it)
# --------------------------------------------------------------------------------------------
def load_name_pools(sim_path):
    pools = {}
    try:
        tree = ast.parse(open(sim_path, encoding="utf-8").read())
        for n in tree.body:
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("MALE_NAMES", "FEMALE_NAMES", "LAST_NAMES"):
                pools[n.targets[0].id] = ast.literal_eval(n.value)
    except Exception as e:
        print("  (could not read name pools from simulator:", e, ") using built-in lists)")
    pools.setdefault("MALE_NAMES", ["James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph"])
    pools.setdefault("FEMALE_NAMES", ["Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan"])
    pools.setdefault("LAST_NAMES", ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Wilson"])
    return pools

class NameFactory:
    def __init__(self, pools, taken):
        self.p = pools; self.taken = set(taken)
    def make(self, rng, gender=None):
        for _ in range(200):
            g = gender or rng.choice(["Male", "Female"])
            first = rng.choice(self.p["MALE_NAMES"] if g == "Male" else self.p["FEMALE_NAMES"])
            full = f"{first} {rng.choice(self.p['LAST_NAMES'])}"
            if full not in self.taken:
                self.taken.add(full); return full, g
        g = gender or "Male"
        first = rng.choice(self.p["MALE_NAMES"] if g == "Male" else self.p["FEMALE_NAMES"])
        full = f"{first} {chr(65 + rng.randrange(26))}. {rng.choice(self.p['LAST_NAMES'])}"
        self.taken.add(full); return full, g
    def surname(self, rng): return rng.choice(self.p["LAST_NAMES"])

# --------------------------------------------------------------------------------------------
# SVG city shapes -> 1-hectare cell masks
# --------------------------------------------------------------------------------------------
def parse_svg_path(d):
    toks = re.findall(r"[MmHhVvLlZz]|-?\d+(?:\.\d+)?", d)
    polys, cur, x, y, i, cmd = [], [], 0.0, 0.0, 0, None
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in "Zz":
                if cur: polys.append(cur); cur = []
            continue
        if cmd in "Mm":
            x, y = (float(t), float(toks[i + 1])) if cmd == "M" else (x + float(t), y + float(toks[i + 1]))
            if cur: polys.append(cur)
            cur = [(x, y)]; i += 2; cmd = "L" if cmd == "M" else "l"
        elif cmd in "Ll":
            nx, ny = (float(t), float(toks[i + 1])) if cmd == "L" else (x + float(t), y + float(toks[i + 1]))
            x, y = nx, ny; cur.append((x, y)); i += 2
        elif cmd in "Hh":
            x = float(t) if cmd == "H" else x + float(t); cur.append((x, y)); i += 1
        elif cmd in "Vv":
            y = float(t) if cmd == "V" else y + float(t); cur.append((x, y)); i += 1
        else: i += 1
    if cur: polys.append(cur)
    return polys

def point_in_polys(px, py, polys):
    inside = False
    for poly in polys:
        n = len(poly)
        for k in range(n):
            x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % n]
            if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: inside = not inside
    return inside

def load_city_cells(svg_path):
    """{city: set of (cx, cy)} - every 1-ha cell whose centre lies inside the city's SVG shape"""
    txt = open(svg_path, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"<path\b(.*?)/>", txt, re.S):
        attrs = m.group(1)
        mid = re.search(r'\bid="([^"]+)"', attrs); md = re.search(r'\bd="([^"]+)"', attrs)
        if not mid or not md or mid.group(1) not in CITY_DATA: continue
        polys = parse_svg_path(md.group(1))
        xs = [p[0] for pl in polys for p in pl]; ys = [p[1] for pl in polys for p in pl]
        cells = {(cx, cy) for cx in range(int(min(xs)), int(max(xs)) + 1) for cy in range(int(min(ys)), int(max(ys)) + 1)
                 if point_in_polys(cx + .5, cy + .5, polys)}
        out[mid.group(1)] = cells
    return out

# --------------------------------------------------------------------------------------------
# STREETS, LOTS  (deterministic per city: the same seed always gives the same candidate lots)
# --------------------------------------------------------------------------------------------
GENERIC_NS = ["Washington Street", "Jefferson Street", "Madison Street", "Monroe Street", "Jackson Street", "Harrison Street", "Lincoln Avenue",
              "Franklin Street", "Walnut Street", "Maple Street", "Elm Street", "Oak Street", "Sycamore Street", "Poplar Street", "Locust Street",
              "Cherry Street", "Chestnut Street", "Hickory Street", "Mulberry Street", "Church Street", "Mill Street", "Race Street", "Water Street",
              "Park Avenue", "College Avenue", "Orchard Lane", "Union Street", "Liberty Street", "Vine Street", "Pine Street", "Cedar Street", "Beech Street"]
GENERIC_EW = ["Main Street", "Market Street", "Broadway", "Mulberry Street", "Vine Street", "High Street", "Mill Street", "Canal Street", "Pearl Street",
              "Third Street", "Fourth Street", "Fifth Street", "Sixth Street", "Seventh Street", "Eighth Street", "Ninth Street", "Tenth Street",
              "Eleventh Street", "Twelfth Street", "Kentucky Avenue", "Ohio Street", "Wabash Avenue", "Lafayette Street", "Spring Street",
              "Depot Street", "Railroad Street", "Elm Street", "Fair Avenue", "Hospital Road", "School Street", "Center Street", "State Street"]
REAL_STREETS = {  # (north-south, east-west) - real streets of these cities
    "Indianapolis": (["Meridian Street", "Capitol Avenue", "Illinois Street", "Pennsylvania Street", "Delaware Street", "Alabama Street", "College Avenue", "Senate Avenue"], ["Washington Street", "Market Street", "Ohio Street", "Michigan Street", "New York Street", "Maryland Street", "Georgia Street", "Vermont Street"]),
    "Fort Wayne": (["Calhoun Street", "Clinton Street", "Harrison Street", "Barr Street", "Fairfield Avenue", "Anthony Boulevard", "Lafayette Street"], ["Main Street", "Wayne Street", "Jefferson Boulevard", "Berry Street", "Creighton Avenue", "Washington Boulevard"]),
    "South Bend": (["Michigan Street", "Main Street", "Lafayette Boulevard", "Notre Dame Avenue", "Eddy Street", "Ironwood Drive"], ["Washington Street", "Jefferson Boulevard", "Colfax Avenue", "Western Avenue", "Lincoln Way West", "Sample Street"]),
    "Evansville": (["Fulton Avenue", "Weinbach Avenue", "Kentucky Avenue", "Green River Road", "Court Street", "Vann Avenue"], ["Franklin Street", "Lincoln Avenue", "Diamond Avenue", "Riverside Drive", "Main Street", "Washington Avenue"]),
    "Gary": (["Broadway", "Grant Street", "Virginia Street", "Massachusetts Street", "Clark Road", "Tennessee Street"], ["Fifth Avenue", "Eleventh Avenue", "Ridge Road", "Fourth Avenue", "Fifteenth Avenue", "Ridge Street"]),
    "Bloomington": (["Walnut Street", "College Avenue", "Rogers Street", "Jordan Avenue", "Indiana Avenue", "Fee Lane"], ["Kirkwood Avenue", "Third Street", "Tenth Street", "Atwater Avenue", "Seventh Street", "Hillside Drive"]),
    "West Lafayette": (["State Street", "Northwestern Avenue", "Salisbury Street", "Grant Street", "Chauncey Avenue", "Littleton Street"], ["Stadium Avenue", "Harrison Street", "Fowler Avenue", "Sheetz Street", "Navajo Street", "Wiggins Street"]),
    "Lafayette": (["Main Street", "Union Street", "Ninth Street", "Sagamore Parkway", "Teal Road", "Concord Road"], ["Fifth Street", "Greenbush Street", "Elmwood Avenue", "South Street", "Wabash Avenue", "Brown Street"]),
    "Muncie": (["Walnut Street", "Jackson Street", "Madison Street", "Wheeling Avenue", "Macedonia Avenue", "Tillotson Avenue"], ["Charles Street", "McGalliard Road", "Kilgore Avenue", "Memorial Drive", "Jackson Street", "Howard Street"]),
    "Terre Haute": (["Wabash Avenue", "Poplar Street", "Ohio Boulevard", "Seventh Street", "Fruitridge Avenue", "Third Street"], ["Cherry Street", "Lafayette Road", "Margaret Avenue", "Locust Street", "Sixteenth Street", "Maple Avenue"]),
    "Michigan City": (["Franklin Street", "Washington Street", "Michigan Boulevard", "Karwick Road", "Spring Street", "Pine Street"], ["Tenth Street", "Coolspring Avenue", "Michigan Avenue", "Sheridan Avenue", "Eleventh Street", "Ninth Street"]),
    "Valparaiso": (["Franklin Street", "Calumet Avenue", "Washington Street", "Campbell Street", "Morgan Boulevard", "Sturdy Road"], ["Lincolnway", "Indiana Avenue", "Chicago Street", "Evans Avenue", "Division Road", "Sixth Street"]),
    "Vincennes": (["Second Street", "Sixth Street", "Fifteenth Street", "Hart Street", "Busseron Street", "Willow Street"], ["Main Street", "Broadway", "Barnett Street", "Scott Street", "Vigo Street", "Shelby Street"]),
    "Madison": (["Main Street", "Jefferson Street", "Walnut Street", "Mulberry Street", "Mill Street", "Poplar Lane"], ["Third Street", "Second Street", "Vine Street", "Park Avenue", "Presbyterian Avenue", "Cragmont Street"]),
    "Columbus": (["Washington Street", "Jackson Street", "Lindsey Street", "Brown Street", "Pearl Street", "Chestnut Street"], ["Third Street", "Fourth Street", "Tipton Lane", "California Street", "Hawcreek Avenue", "Cottage Avenue"]),
    "Kokomo": (["Main Street", "Buckeye Street", "Union Street", "Washington Street", "Apperson Way", "Sycamore Street"], ["Markland Avenue", "Sycamore Street", "Superior Street", "Jefferson Street", "Boulevard Street", "Lincoln Road"]),
}

def build_city_geometry(name, cells):
    """Deterministic street lattice and candidate lots for one city.  Local metres: x east, y south from the city's NW corner."""
    rng = seeded(SCHEMA_SEED, "geom", name)
    minx = min(c[0] for c in cells); miny = min(c[1] for c in cells)
    maxx = max(c[0] for c in cells); maxy = max(c[1] for c in cells)
    W = (maxx - minx + 1) * CELL_M; H = (maxy - miny + 1) * CELL_M
    def inside(x, y):
        return ((int(math.floor(x / CELL_M)) + minx, int(math.floor(y / CELL_M)) + miny) in cells)
    def inside_b(x, y, eps=1e-3):
        return any(inside(x + dx, y + dy) for dx in (-eps, eps) for dy in (-eps, eps))
    cxm = sum(c[0] + .5 for c in cells) / len(cells); cym = sum(c[1] + .5 for c in cells) / len(cells)
    # centre = the in-mask cell nearest the centroid
    cc = min(cells, key=lambda c: (c[0] + .5 - cxm) ** 2 + (c[1] + .5 - cym) ** 2)
    center = ((cc[0] - minx + .5) * CELL_M, (cc[1] - miny + .5) * CELL_M)
    rmax = max(math.hypot(((c[0] - minx + .5) * CELL_M - center[0]), ((c[1] - miny + .5) * CELL_M - center[1])) for c in cells) + 1
    SP = 200.0
    ox = (center[0] % SP); oy = (center[1] % SP)       # lattice passes through the centre
    xs = [ox + k * SP for k in range(-1, int(W // SP) + 2) if -1 <= ox + k * SP <= W + 1]
    ys = [oy + k * SP for k in range(-1, int(H // SP) + 2) if -1 <= oy + k * SP <= H + 1]
    ns_names, ew_names = [], []
    real_ns, real_ew = REAL_STREETS.get(name, ([], []))
    pool_ns = list(real_ns) + [g for g in GENERIC_NS if g not in real_ns]
    pool_ew = list(real_ew) + [g for g in GENERIC_EW if g not in real_ew]
    # the street nearest the centre gets the first (most important) name
    order_x = sorted(range(len(xs)), key=lambda i: abs(xs[i] - center[0]))
    order_y = sorted(range(len(ys)), key=lambda j: abs(ys[j] - center[1]))
    ns_names = [None] * len(xs); ew_names = [None] * len(ys)
    taken = set(); rr = rng
    pool_ns2 = pool_ns[:len(real_ns)] + rr.sample(pool_ns[len(real_ns):], len(pool_ns) - len(real_ns))
    pool_ew2 = pool_ew[:len(real_ew)] + rr.sample(pool_ew[len(real_ew):], len(pool_ew) - len(real_ew))
    if "Main Street" in pool_ew2 and "Main Street" not in real_ew: pool_ew2.remove("Main Street"); pool_ew2.insert(0, "Main Street")
    for rank, i in enumerate(order_x):
        nm = next(n for n in pool_ns2 if n not in taken) if rank < len(pool_ns2) else f"{rank + 1}th Avenue"; taken.add(nm); ns_names[i] = nm
    for rank, j in enumerate(order_y):
        nm = next((n for n in pool_ew2 if n not in taken), f"{rank + 1}th Street"); taken.add(nm); ew_names[j] = nm
    streets, lots = [], []
    def add_segments(orient, idx, fixed, positions, names):
        for k in range(len(positions) - 1):
            a, b = positions[k], positions[k + 1]
            mid = (a + b) / 2
            ok = inside_b(fixed, mid) if orient == "NS" else inside_b(mid, fixed)
            if not ok: continue
            streets.append({"orient": orient, "name": names[idx], "fixed": fixed, "from": a, "to": b, "block": k})
    for i, x in enumerate(xs): add_segments("NS", i, x, ys, ns_names)
    for j, y in enumerate(ys): add_segments("EW", j, y, xs, ew_names)
    # lots on both sides of every street segment
    for si, sg in enumerate(streets):
        a, b, f = sg["from"], sg["to"], sg["fixed"]
        mid = (a + b) / 2
        mx, my = (f, mid) if sg["orient"] == "NS" else (mid, f)
        frac = min(1.0, math.hypot(mx - center[0], my - center[1]) / rmax)
        n = 8 if frac < .35 else (6 if frac < .65 else 4)
        usable_a, usable_b = a + 10, b - 10
        wlot = (usable_b - usable_a) / n
        for side in (0, 1):
            for slot in range(n):
                t = usable_a + (slot + .5) * wlot
                depth = 30 + 35 * frac * rng.uniform(.5, 1.3)
                off = (10 + depth / 2) * (-1 if side == 0 else 1)
                x, y = (f + off, t) if sg["orient"] == "NS" else (t, f + off)
                if not inside(x, y): continue
                w_, d_ = (depth, wlot * .94) if sg["orient"] == "NS" else (wlot * .94, depth)   # x-size, y-size
                number = 100 * sg["block"] + 2 * slot + side + (1 if side else 0) * 0
                lots.append({"street": sg["name"], "orient": sg["orient"], "seg": si, "side": side, "slot": slot, "x": round(x, 1), "y": round(y, 1),
                             "w": round(w_, 1), "d": round(d_, 1), "number": 100 * sg["block"] + 2 * slot + (1 if side else 0) + 2,
                             "dist": math.hypot(x - center[0], y - center[1])})
    # de-duplicate address numbers per street (blocks restart per segment index; a street may be cut by water so keep unique)
    seen = Counter()
    for lot in lots:
        k = (lot["street"], lot["number"], lot["orient"], lot["side"])
        seen[k] += 1
    return {"minx": minx, "miny": miny, "W": W, "H": H, "center": center, "rmax": rmax, "streets": streets, "lots": lots,
            "ns": [{"name": n, "x_m": x} for n, x in zip(ns_names, xs)], "ew": [{"name": n, "y_m": y} for n, y in zip(ew_names, ys)]}

def rects_overlap(a, b):
    return abs(a["x"] - b["x"]) * 2 < (a["w"] + b["w"]) * .8 and abs(a["y"] - b["y"]) * 2 < (a["d"] + b["d"]) * .8

def to_latlon(city, x_m, y_m, geo):
    cd = CITY_DATA[city]; cx, cy = geo["center"]
    dn = -(y_m - cy); de = x_m - cx          # metres north, east of the centre
    lat = cd["lat"] + dn / 111_320.0
    lon = cd["lon"] + de / (111_320.0 * math.cos(math.radians(cd["lat"])))
    return round(lat, 6), round(lon, 6)

# --------------------------------------------------------------------------------------------
# POLITICIAN WEALTH / SALARY / BIRTH
# --------------------------------------------------------------------------------------------
def pick_birth(p, rng):
    home, state = p["home_city"], p["home_state"]
    bdate = p.get("birth_date") or f"{p['birth_year']}-06-15"
    hosp_here = [c for c in cities_in_state(state) if CITY_DATA[c].get("hospital")]
    def weighted(cands):
        return rng.choices(cands, weights=[6.0 if c == home else 1.5 / (0.3 + city_distance(c, home)) for c in cands])[0]
    r = rng.random()
    if hosp_here and r < 0.92: city = weighted(hosp_here)
    else:
        others = [c for c in ALL_CITIES if CITY_DATA[c].get("hospital")]
        city = weighted(others) if r < 0.985 else home
    hosp = CITY_DATA[city].get("hospital")
    return {"city": city, "state": CITY_DATA[city]["state"], "hospital": hosp, "place_type": "hospital" if hosp else "home birth",
            "born_in_home_city": city == home, "same_region_as_home_state": CITY_DATA[city]["state"] == state, "birth_date": bdate}

def collect_people(d):
    P = d["politicians"]
    tenures = defaultdict(list)
    for o in d.get("all_officeholders", []):
        end = o.get("end_year"); end = CURRENT_YEAR if end is None else min(end, CURRENT_YEAR)
        tenures[o["name"]].append((o["office"], o["start_year"], max(end, o["start_year"] + 1)))
    first_year, wins = {}, Counter()
    for n, c in d.get("all_candidates", {}).items():
        ys = [e["year"] for e in c.get("elections", [])]
        if ys: first_year[n] = min(ys)
        wins[n] = sum(1 for e in c.get("elections", []) if str(e.get("result", "")).lower().startswith("win"))
    for n, tl in tenures.items():
        first_year[n] = min(first_year.get(n, 9999), min(t[1] for t in tl))
    return P, tenures, first_year, wins

def compute_person(name, p, tl, first_yr, wins, seed):
    rng = seeded(seed, "person", name)
    city, state = p["home_city"], p["home_state"]
    f = income_factor(city); tax = STATE_TAX.get(state, .046)
    dead = p.get("death_year") is not None
    age = (p.get("death_age") or (p["death_year"] - p["birth_year"])) if dead else (p.get("age") or (CURRENT_YEAR - p["birth_year"]))
    by_office = defaultdict(float)
    for office, s, e in tl: by_office[office] += max(1, e - s)
    office_years = sum(by_office.values())
    office_pay = sum(SALARIES[o] * y for o, y in by_office.items())
    best = max(tl, key=lambda t: (OFFICE_RANK[t[0]], t[1])) if tl else None
    last = max(tl, key=lambda t: t[1]) if tl else None
    career = p.get("pre_politics_career")
    pre_income = round(f * REPUBLIC_AVG_INCOME * CAREER_MULT.get(career, 1.0) * rng.uniform(.85, 1.2), -2)
    salary = {"salary_basis": "Modelled on real pay for the equivalent office (U.S. House/Senate $174,000, Indiana governor ~$161,000, VP ~$285,000, President $400,000); constant dollars",
              "highest_office": best[0] if best else None, "current_or_last_office": last[0] if last else None,
              "annual_salary_current_or_last_office": SALARIES[last[0]] if last else None, "years_in_office": round(office_years, 1),
              "career_office_earnings": round(office_pay), "estimated_pre_politics_annual_income": pre_income, "pre_politics_career": career}
    working = max(0.0, min(age, 70) - 22 - office_years)
    career_sav = pre_income * (1 - tax) * rng.uniform(.08, .18) * working
    office_sav = office_pay * (1 - tax) * rng.uniform(.25, .45)
    inherited = rng.lognormvariate(math.log(140_000 * f ** 0.8), 0.95)
    growth = 1 + max(0, age - 28) * rng.uniform(.006, .014)
    rank = OFFICE_RANK[best[0]] if best else 0
    success = 1 + 0.30 * rank + 0.015 * office_years + 0.02 * wins.get(name, 0)
    qual = 0.80 + (p.get("quality") or 50) / 150
    nw = (inherited + career_sav + office_sav) * growth * success * qual * rng.lognormvariate(0, .5)
    if rng.random() < .06: nw *= rng.uniform(2.5, 9)
    nw = int(round(max(nw, 110_000 * f), -2))
    tot = inherited + career_sav + office_sav
    comp = {"family_wealth_and_inheritance": int(round(nw * inherited / tot, -2)), "career_savings": int(round(nw * career_sav / tot, -2)),
            "office_salary_savings": int(round(nw * office_sav / tot, -2))}
    birth = pick_birth(p, rng)
    b = p["birth_year"]
    start = b + rng.randint(24, 38)
    if first_yr is not None: start = min(start, first_yr - rng.randint(0, 3))
    start = max(start, b + 21)
    end = p["death_year"] if dead else None
    if end is not None and start >= end: start = end - 1
    return {"name": name, "city": city, "state": state, "dead": dead, "net_worth": nw, "net_worth_components": comp,
            "net_worth_as_of": (f"{p['death_date']}" if dead and p.get("death_date") else (str(p.get("death_year")) if dead else CURRENT_DATE)),
            "salary": salary, "birth": birth, "own_from": start, "own_to": end, "gender": p.get("gender"), "age": age,
            "quality": p.get("quality") or 50, "career": career}

def iter_person_records(d):
    for sec in ("politicians", "all_candidates"):
        for rec in d.get(sec, {}).values(): yield rec
    for rec in d.get("all_officeholders", []): yield rec
    for sec in ("representatives", "governors", "senators"):
        for rec in d.get(sec, {}).values(): yield rec
    for sec in ("president", "vice_president"):
        if d.get(sec): yield d[sec]

# --------------------------------------------------------------------------------------------
# HOUSES
# --------------------------------------------------------------------------------------------
HOUSE_TIERS = [("cottage", .17, (650, 1250)), ("standard", .55, (1250, 2400)), ("large", .21, (2400, 3800)),
               ("manor", .06, (3800, 6500)), ("estate", .01, (6500, 12000))]
TIER_PLOT_MULT = {"cottage": .8, "standard": 1.0, "large": 1.3, "manor": 2.0, "estate": 3.0}
TIER_PPSF_MULT = {"cottage": .92, "standard": 1.0, "large": 1.15, "manor": 1.35, "estate": 1.7}
DECADE_WEIGHTS = [(1830, 1899, 4), (1900, 1929, 12), (1930, 1949, 9), (1950, 1969, 22), (1970, 1989, 20), (1990, 2009, 20), (2010, 9999, 13)]

def ppsf(city, tier): return CITY_DATA[city]["home"] * .86 / 1750.0 * TIER_PPSF_MULT[tier]
def land_price(city): return CITY_DATA[city]["home"] * .14 / 1000.0
def house_value(sqft, stories, tier, plot_m2, city, rng=None):
    base = sqft * ppsf(city, tier) * (1.04 if stories > 1 else 1.0) + plot_m2 * land_price(city)
    if rng: base *= rng.uniform(.93, 1.10)
    return int(round(base, -2))
def tier_from_desired(desired, city):
    sqft = desired / (CITY_DATA[city]["home"] * .86 / 1750.0 * 1.25)
    for name, _, (lo, hi) in HOUSE_TIERS:
        if sqft < hi: return name
    return "estate"
def overlaps(s, e, f, t): return s <= (t if t is not None else 10 ** 9) and f <= (e if e is not None else 10 ** 9)

STYLES = [  # (name, first year, last year)
    ("Federal-style", 1800, 1860), ("Greek Revival", 1830, 1880), ("Italianate", 1850, 1895), ("Queen Anne", 1880, 1915), ("Folk Victorian", 1870, 1915),
    ("American Foursquare", 1900, 1935), ("Craftsman bungalow", 1905, 1940), ("Tudor Revival", 1915, 1945), ("Colonial Revival", 1900, 1960),
    ("Cape Cod", 1935, 1965), ("Minimal Traditional", 1935, 1960), ("ranch", 1950, 1985), ("split-level", 1955, 1985), ("Contemporary", 1970, 2000),
    ("Neo-eclectic traditional", 1985, 2026), ("modern farmhouse", 2005, 2030), ("Craftsman-inspired", 1995, 2030), ("Neo-colonial", 1965, 2030)]
LIMESTONE_CITIES = {"Bloomington", "Bedford", "Martinsville", "Columbus"}
def pick_construction(city, tier, year, rng, stories):
    rural = CITY_DATA[city]["pop"] < 300
    wts = {"brick": 30, "wood": 52, "stone": 4}
    if year < 1900: wts = {"brick": 55, "wood": 35, "stone": 10}
    elif year < 1940: wts = {"brick": 42, "wood": 50, "stone": 5}
    elif 1950 <= year < 1985: wts = {"brick": 38, "wood": 56, "stone": 3}
    if city in LIMESTONE_CITIES: wts["stone"] = wts["stone"] * 6 + 6
    if tier in ("manor", "estate"): wts["brick"] *= 1.4; wts["stone"] *= 2.2
    fam = rng.choices(list(wts), weights=list(wts.values()))[0]
    if fam == "brick":
        wt = rng.choice(["red clay brick", "red clay brick", "buff brick", "brick veneer over wood frame", "brick veneer over wood frame"]); walls = wt
    elif fam == "stone":
        wt = "Indiana limestone"; walls = "locally quarried Indiana limestone" if city in LIMESTONE_CITIES else "Indiana limestone veneer"
    else:
        if year < 1940: wt = rng.choice(["painted wood clapboard", "wood clapboard", "cedar shingle"])
        elif year < 1975: wt = rng.choice(["aluminium siding", "vinyl siding", "wood clapboard", "asbestos-free fibre-cement siding"])
        else: wt = rng.choice(["vinyl siding", "vinyl siding", "vinyl siding", "fibre-cement (HardiePlank) siding", "engineered-wood siding"])
        walls = wt
    roof = rng.choices(["architectural asphalt shingle", "3-tab asphalt shingle", "standing-seam metal", "slate", "wood shake"],
                       weights=[62 if year > 1975 else 40, 18 if year > 1960 else 25, 10 if year > 1990 else 3, 6 if year < 1930 or tier in ("manor", "estate") else 1, 1])[0]
    foundation = rng.choices(["poured-concrete basement", "concrete-block basement", "crawlspace", "slab-on-grade", "limestone-block foundation"],
                             weights=[34, 26, 20, 16 if year > 1950 else 3, 4 if year < 1920 else .3])[0]
    heat = rng.choices(["natural-gas forced air", "natural-gas boiler/radiators", "electric heat pump", "propane forced air", "geothermal heat pump"],
                       weights=[66 if year > 1950 else 40, 6 if year < 1950 else 1, 16 if year > 1990 else 3, 7 if rural else 2, 2 if year > 2000 else 0])[0]
    windows = "double-pane vinyl" if year > 1985 else rng.choice(["original wood double-hung", "replacement vinyl double-pane", "aluminium storm windows"])
    garage = rng.choices(["none", "detached 1-car", "attached 1-car", "attached 2-car", "attached 3-car"],
                         weights=[16 if year < 1945 else 2, 14, 12, 45 if year > 1960 else 12, 13 if tier in ("large", "manor", "estate") else 2])[0]
    return {"walls": walls, "wall_family": fam, "wall_type": wt, "roof": roof, "foundation": foundation, "heating": heat, "windows": windows, "garage": garage}

def style_for(year, tier, rng):
    ok = [s for s in STYLES if s[1] <= year <= s[2] + 25]
    nm = rng.choice(ok)[0] if ok else "traditional"
    return nm if tier != "cottage" else nm + " cottage"

FEATURES = ["a finished basement", "a covered front porch", "a screened three-season porch", "a fenced back yard", "a wood-burning fireplace", "a vegetable garden",
            "a back deck", "a sump pump and French drain", "a sun room", "a home office", "a workshop", "a wood stove", "a mature oak shade tree", "a detached pole barn",
            "a basement rec room", "a patio with a fire pit", "an in-ground pool", "a storm shelter", "a covered back porch", "a hobby garage", "a rain-barrel garden",
            "a heated sunroom", "a library nook", "a mudroom off the kitchen", "an apple tree orchard"]

def finalize_rooms(h, rng):
    sqft = h["sqft"]
    bed = max(1, min(3, round(sqft / rng.uniform(420, 560)))) if h["tier"] == "cottage" else max(2, min(10, round(sqft / rng.uniform(480, 700))))
    full = max(1, min(bed + 1, round(bed * rng.uniform(.5, .95))))
    half = 0 if sqft < 1800 else min(3, int(rng.random() * (1 + sqft / 3500)))
    h["bedrooms"], h["full_baths"], h["half_baths"] = bed, full, half

def story_probs(tier, year):
    p = {1: .50, 2: .42, 3: .08} if year >= 1950 else {1: .22, 2: .65, 3: .13}
    if tier == "cottage": p = {1: .78, 2: .21, 3: .01}
    elif tier in ("manor", "estate"): p = {1: .10, 2: .62, 3: .28}
    return p

def make_house_record(city, lot, tier, year, rng, seed_id):
    cd = CITY_DATA[city]
    lo, hi = [t[2] for t in HOUSE_TIERS if t[0] == tier][0]
    sqft = int(round(rng.triangular(lo, hi, lo + (hi - lo) * .4), -1))
    sp = story_probs(tier, year); stories = rng.choices([1, 2, 3], weights=[sp[1], sp[2], sp[3]])[0]
    ren = sorted(rng.randint(year + 20, CURRENT_YEAR - 1) for _ in range(rng.choice([0, 1, 1, 2] if year < CURRENT_YEAR - 70 else [0, 0, 1]))) if year + 21 < CURRENT_YEAR - 1 else []
    plot_m2 = int(round(lot["w"] * lot["d"] * TIER_PLOT_MULT[tier] * rng.uniform(.9, 1.0), -1))
    h = {"tier": tier, "year_built": year, "stories": stories, "sqft": sqft, "renovated": ren, "plot_m2": plot_m2,
         "features": rng.sample(FEATURES, rng.choice([2, 3, 3, 4, 5] if tier in ("manor", "estate") else [1, 2, 2, 3]))}
    finalize_rooms(h, rng)
    h["construction"] = pick_construction(city, tier, year, rng, stories)
    h["style"] = style_for(year, tier, rng)
    h["value"] = house_value(sqft, stories, tier, plot_m2, city, rng)
    return h

def latent_value(h, city): return h["sqft"] * ppsf(city, h["tier"]) + h["plot_m2"] * land_price(city)

def estate_class_for(m2):
    if m2 < 800: return "small town lot"
    if m2 < 2000: return "standard residential lot"
    if m2 < 5000: return "large lot"
    if m2 < 20000: return "acreage"
    return "country estate grounds"

def estate_size_text(m2):
    ha = m2 / 10000
    return f"{ha:.2f} ha ({m2 / 4046.86:.2f} acres)"

def _a(w): return ("an " if w[:1].lower() in "aeiou" else "a ") + w
def words_num(n): return {1: "one", 2: "two", 3: "three"}.get(n, str(n))
def _join(items): return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]

def describe_house(rec):
    c = rec["construction"]
    s1 = (f"{_a(words_num(rec['stories']) + '-storey')} {rec['style']} home of {rec['living_area_sqft']:,} sq ft ({rec['living_area_m2']:,} m²), built in {rec['year_built']} "
          f"at {rec['address']}, {rec['city']}, Indiana.")
    s2 = (f"It has {c['walls']} walls on a {c['foundation']}, {_a(c['roof'])} roof, {c['windows']} windows and {c['heating']} heating; parking is {c['garage']}.")
    ren = rec.get("renovated") or []
    s3 = (f"Inside are {rec['bedrooms']} bedrooms and {rec['bathrooms_total']:g} bathrooms. It stands on {rec['plot']['area_hectares']} ha ({rec['estate_class']}) "
          f"with {_join(rec['features'])}.")
    s4 = (f"Renovated in {_join([str(r) for r in ren])}. " if ren else "") + f"Assessed value {money(rec['assessed_value'])}."
    return " ".join([s1, s2, s3, s4])

# --------------------------------------------------------------------------------------------
# BUSINESSES / CIVIC / GOVERNMENT
# --------------------------------------------------------------------------------------------
BUSINESS_TYPES = [("Diner", "{s}'s Diner"), ("Hardware store", "{s} Hardware"), ("Pharmacy", "{s} Drug"), ("Insurance agency", "{s} Insurance Agency"),
                  ("Auto repair", "{s} Auto Service"), ("Grocery", "{s}'s Market"), ("Barbershop", "{s}'s Barber Shop"), ("Law office", "{s} & Associates, Attorneys"),
                  ("Family dentist", "{s} Family Dentistry"), ("Credit union", "{s} Community Credit Union"), ("Tavern", "{s}'s Tap"), ("Pizzeria", "{s}'s Pizza"),
                  ("Funeral home", "{s} Funeral Home"), ("Farm supply co-op", "{s} Farm & Feed"), ("Bank", "{s} State Bank"), ("Gas station & convenience", "{s} Fuel & Go"),
                  ("Real estate office", "{s} Realty"), ("Florist", "{s} Flowers"), ("Bakery", "{s}'s Bakery"), ("Hair salon", "{s} Salon"), ("Tire & lube", "{s} Tire"),
                  ("Gift shop", "{s} Gifts"), ("Veterinary clinic", "{s} Animal Clinic"), ("Printing shop", "{s} Printing"), ("Coffee shop", "{s} Coffee House"),
                  ("Appliance store", "{s} Appliance"), ("Plumbing & heating", "{s} Plumbing & Heating"), ("Machine shop", "{s} Machine & Tool"), ("Orthodontist", "{s} Orthodontics"),
                  ("Optometrist", "{s} Eye Care"), ("Chiropractor", "{s} Chiropractic")]

def church_names(label, n, rng):
    pools = {"Baptist": ["First Baptist Church", "Calvary Baptist Church", "Grace Baptist Church", "Mount Zion Missionary Baptist Church", "Community Bible Church", "Faith Assembly of God",
                         "Victory Pentecostal Church", "New Life Church of Christ", "Southside Baptist Church", "Eastview Church of the Nazarene"],
             "Catholic": ["St. Mary Catholic Church", "St. John the Baptist Catholic Church", "St. Joseph Catholic Church", "Our Lady of Perpetual Help", "Holy Family Catholic Church",
                          "St. Patrick Catholic Church", "St. Michael Catholic Church", "Sacred Heart Catholic Church", "St. Anne Catholic Church", "Holy Cross Catholic Church"],
             "Presbyterian": ["First Presbyterian Church", "First United Methodist Church", "Trinity Lutheran Church", "Christ Episcopal Church", "St. Paul's United Church of Christ",
                              "Westminster Presbyterian Church", "Zion Lutheran Church", "Central Christian Church (Disciples of Christ)", "Emmanuel United Methodist Church", "Wesley Chapel UMC"]}
    p = pools[label]; rng.shuffle(p)
    return [p[i % len(p)] if i < len(p) else p[i % len(p)] + f" ({i // len(p) + 1})" for i in range(n)]

FEDERAL_BUILDINGS = [("Indiana Statehouse (Capitol of the Republic)", 2600, 4), ("Senate Chamber", 1500, 2), ("House of Representatives Hall", 1800, 2),
                     ("Governor's Residence (Executive Mansion)", 1400, 3), ("Vice President's Residence", 700, 2), ("Federal Executive Offices", 1900, 3),
                     ("Supreme Court of the Republic", 1100, 3), ("Treasury & Revenue Department", 1200, 3), ("State Library & Archives", 1600, 3),
                     ("Department of Defense & National Guard Armory", 2100, 2), ("Electoral Commission Hall", 800, 2), ("Census & Statistics Bureau", 800, 2)]
REGION_BUILDINGS = [("Regional Capitol", 1300, 2), ("Regional Governor's Residence", 800, 2), ("Regional Courthouse", 700, 3), ("Regional Administration Building", 900, 3),
                    ("Regional Treasury & Land Office", 600, 2), ("Regional Archives & Records", 600, 2)]

# --------------------------------------------------------------------------------------------
# REGISTRY CONSTRUCTION
# --------------------------------------------------------------------------------------------
def assign_households(n_houses, pop, bedrooms, rng):
    """household sizes for n houses summing exactly to pop; size <= 2 x bedrooms"""
    dist = [1] * 28 + [2] * 34 + [3] * 15 + [4] * 13 + [5] * 6 + [6] * 3 + [7]
    sizes = [rng.choice(dist) for _ in range(n_houses)]
    cap = [max(1, 2 * b) for b in bedrooms]
    sizes = [min(s, c) for s, c in zip(sizes, cap)]
    diff = pop - sum(sizes); guard = 0
    while diff != 0 and guard < 200000:
        i = rng.randrange(n_houses); guard += 1
        if diff > 0 and sizes[i] < cap[i]: sizes[i] += 1; diff -= 1
        elif diff < 0 and sizes[i] > 1: sizes[i] -= 1; diff += 1
    return sizes

def draw_year(city, rng):
    founded = CITY_DATA[city]["founded"]
    while True:
        lo, hi, w = rng.choices(DECADE_WEIGHTS, weights=[d[2] for d in DECADE_WEIGHTS])[0][:3]
        y = rng.randint(max(lo, founded + 4), min(hi, CURRENT_YEAR - 3)) if max(lo, founded + 4) <= min(hi, CURRENT_YEAR - 3) else None
        if y: return y

def new_property_base(city, kind, ptype, lot, pid, name=None):
    return {"id": pid, "type": ptype, "kind": kind, "city": city, "state": CITY_DATA[city]["state"],
            "street": lot["street"], "number": lot["number"], "address": f"{lot['number']} {lot['street']}", "lot_index": lot["idx"]}

def build_city(city, cells, politicians, namefac, officials, seed, geo=None):
    """Create every building of one city (done once; the result is stored in the JSON and never rebuilt)."""
    cd = CITY_DATA[city]; state = cd["state"]; code = CODES[city]; pop = cd["pop"]
    rng = seeded(seed, "city", city)
    geo = geo or build_city_geometry(city, cells)
    lots = geo["lots"]
    for i, lot in enumerate(lots): lot["idx"] = i
    order = sorted(lots, key=lambda l: l["dist"])
    used, chosen, props = set(), [], {}
    def take(candidates, k, near_weight):
        out = []
        pool = [l for l in candidates if l["idx"] not in used]
        keys = sorted(pool, key=lambda l: -(rng.random() ** (1.0 / max(1e-6, math.exp(-near_weight * l["dist"] / geo["rmax"])))))
        for l in keys:
            if len(out) >= k: break
            if any(rects_overlap(l, c) for c in chosen[-400:] if abs(c["x"] - l["x"]) < 160 and abs(c["y"] - l["y"]) < 160): continue
            used.add(l["idx"]); chosen.append(l); out.append(l)
        return out
    # --- sizes ---
    n_gov = 0
    is_fed = city == FEDERAL_CAPITAL_CITY
    is_cap = STATE_CAPITAL.get(state) == city
    gov_specs = (FEDERAL_BUILDINGS if is_fed else []) + (REGION_BUILDINGS if is_cap else [])
    n_civic = []
    civic = []
    sm = namefac.surname
    # schools
    n_k12 = max(1, round(pop / 420)); school_names = [f"{city} High School"] + [f"{city} {w} School" for w in ["Elementary", "Middle", "Intermediate", "Primary"]][:n_k12 * 1]
    for nm in school_names[:max(1, n_k12 + (1 if pop > 300 else 0))]:
        civic.append(("K-12 School", nm, rng.randint(max(1890, cd["founded"] + 10), 2012)))
    civic += [("Fire Department", f"{city} Fire Department Station 1", rng.randint(max(1900, cd["founded"] + 20), 1995)),
              ("Police Department", f"{city} Police Department", rng.randint(max(1890, cd["founded"] + 15), 1990)),
              ("Post Office", f"{city} Post Office", rng.randint(max(1850, cd["founded"] + 5), 1965)),
              ("Public Library", f"{city} Public Library", rng.randint(max(1880, cd["founded"] + 30), 1990)),
              ("City Hall", f"{city} City Hall", rng.randint(max(1870, cd["founded"] + 25), 1980))]
    if pop > 450: civic.append(("Fire Department", f"{city} Fire Department Station 2", rng.randint(1950, 2015)))
    if cd.get("hospital"): civic.append(("Hospital", cd["hospital"], rng.randint(1900, 1985)))
    if cd.get("university"): civic.append(("University / College", cd["university"], rng.randint(1801, 1960)))
    civic += [("Cemetery", f"{city} Cemetery", cd["founded"] + rng.randint(3, 25)), ("Public Park", f"{city} Courthouse Square & Park", cd["founded"] + rng.randint(3, 30))]
    for label, key in (("Baptist", "baptist"), ("Catholic", "catholic"), ("Presbyterian", "presbyterian")):
        tot = max(1, cd["religion"]["baptist"] + cd["religion"]["catholic"] + cd["religion"]["presbyterian"])
        n = int(round(pop / 120.0 * cd["religion"][key] / tot))
        if cd["religion"][key] > 0: n = max(1, n)
        for nm in church_names(label, n, rng):
            civic.append((f"Church ({label} tradition)", nm, rng.randint(max(1840, cd["founded"] + 3), 2005)))
    n_biz = max(6, round(pop / 9.0))
    n_houses0 = max(3, round(pop / 2.45))
    # --- placement: government at the very centre, civic next, businesses on the main streets, houses everywhere ---
    gl = take(order[:max(30, len(order) // 5)], len(gov_specs), 4.0)
    cl = take(order[:max(60, len(order) // 2)], len(civic), 2.0)
    bl = take(order[:max(80, int(len(order) * .6))], n_biz, 3.0)
    n_ph = len(politicians)
    need_house_lots = n_houses0 + int(n_ph * .15) + 4
    hl = take(lots, need_house_lots, 1.2)
    if len(hl) < need_house_lots:
        raise RuntimeError(f"{city}: only {len(hl)} free lots for {need_house_lots} houses")
    pid_n = Counter()
    def nid(kind):
        pid_n[kind] += 1; return f"{code}-{kind}{pid_n[kind]:04d}"
    # government
    for (nm, fp, st), lot in zip(gov_specs, gl):
        pid = nid("G"); r = new_property_base(city, "government", "Government Building", lot, pid)
        yr = rng.randint(max(1870, cd["founded"] + 10), 1990)
        r.update({"name": nm, "year_built": yr, "stories": st, "footprint_m2": fp, "occupant": None, "location": loc_of(city, lot, geo),
                  "description": f"{nm}, {lot['number']} {lot['street']}, {city}: a {st}-storey government building of about {fp:,} m² built in {yr}.",
                  "construction": {"walls": "Indiana limestone" if city in LIMESTONE_CITIES or is_fed else "red brick", "roof": "copper and slate"}})
        props[pid] = r
    civ_ids = {}
    for (typ, nm, yr), lot in zip(civic, cl):
        pid = nid("C"); r = new_property_base(city, "civic", typ, lot, pid)
        r.update({"name": nm, "year_built": int(yr), "stories": 1 if typ in ("Cemetery", "Public Park") else rng.choice([1, 2, 2, 3]), "occupant": None,
                  "location": loc_of(city, lot, geo),
                  "description": f"{nm} ({typ}), {lot['number']} {lot['street']}, {city}, Indiana; opened {int(yr)}."})
        props[pid] = r; civ_ids.setdefault(typ, pid)
    # businesses
    for lot in bl:
        pid = nid("B"); typ, tmpl = rng.choice(BUSINESS_TYPES)
        owner, g = namefac.make(rng); nm = tmpl.format(s=owner.split()[-1])
        yr = draw_year(city, rng)
        r = new_property_base(city, "business", "Business", lot, pid)
        r.update({"name": nm, "category": typ, "owner_name": owner, "year_built": yr, "stories": rng.choice([1, 1, 2]), "employees": rng.randint(1, 18),
                  "location": loc_of(city, lot, geo), "description": f"{nm}, {_a(typ.lower())} at {lot['number']} {lot['street']}, {city}, built {yr} and owned by {owner}."})
        props[pid] = r
    # houses
    houses = []
    for lot in hl[:n_houses0]:
        houses.append(add_house(city, lot, rng, nid, props, geo, tier=None))
    registry_city = {"city": city, "state": state, "code": code, "county": cd["county"], "population": pop, "area_ha": cd["area_ha"],
                     "founded": cd["founded"], "is_state_capital": is_cap, "is_federal_capital_district": is_fed,
                     "hospital_property_id": civ_ids.get("Hospital"), "university_property_id": civ_ids.get("University / College"),
                     "properties": props, "streets": [{"name": s["name"], "orientation": "north-south" if s["orient"] == "NS" else "east-west",
                                                       "line_m": s["fixed"], "from_m": s["from"], "to_m": s["to"], "block": s["block"]} for s in geo["streets"]],
                     "avenues_north_south": geo["ns"], "streets_east_west": geo["ew"], "center_m": [round(geo["center"][0], 1), round(geo["center"][1], 1)],
                     "size_m": [geo["W"], geo["H"]], "origin_cell": [geo["minx"], geo["miny"]], "free_lot_cursor": 0}
    return registry_city, geo

def loc_of(city, lot, geo):
    lat, lon = to_latlon(city, lot["x"], lot["y"], geo)
    return {"x_m": lot["x"], "y_m": lot["y"], "lat": lat, "lon": lon, "elevation_ft": CITY_DATA[city]["elev"]}

def add_house(city, lot, rng, nid, props, geo, tier=None, year=None):
    area = lot["w"] * lot["d"]
    if tier is None:
        ws = []
        for t, w, _ in HOUSE_TIERS:
            target = 1100 * TIER_PLOT_MULT[t]
            ws.append(w * math.exp(-(math.log(max(area, 200) / target) ** 2) / (2 * .8 ** 2)))
        tier = rng.choices([t[0] for t in HOUSE_TIERS], weights=ws)[0]
    year = year or draw_year(city, rng)
    h = make_house_record(city, lot, tier, year, rng, None)
    pid = nid("H"); r = new_property_base(city, "house", "House", lot, pid)
    plot_m2 = h["plot_m2"]
    r.update({"tier": tier, "style": h["style"], "year_built": year, "stories": h["stories"], "living_area_sqft": h["sqft"], "living_area_m2": int(round(h["sqft"] * .092903)),
              "bedrooms": h["bedrooms"], "full_baths": h["full_baths"], "half_baths": h["half_baths"], "bathrooms_total": h["full_baths"] + .5 * h["half_baths"],
              "plot": {"area_m2": plot_m2, "area_hectares": round(plot_m2 / 10000.0, 3)}, "estate_class": estate_class_for(plot_m2), "estate_size": estate_size_text(plot_m2),
              "renovated": h["renovated"], "features": h["features"], "construction": h["construction"], "assessed_value": h["value"],
              "location": loc_of(city, lot, geo), "household_size": 0, "owner": None, "politician_residents_history": []})
    r["description"] = describe_house(r)
    props[pid] = r
    return r

# --------------------------------------------------------------------------------------------
# POLITICIAN HOUSING
# --------------------------------------------------------------------------------------------
def house_intervals(h): return [(o["from"], o["to"], o["name"]) for o in h["politician_residents_history"]]

def free_lot(entry, geo, used_ids):
    lots = geo["lots"]
    for lot in sorted(lots, key=lambda l: (l["dist"] > 0.0, l["idx"])):
        if lot["idx"] in used_ids: continue
        return lot
    return None

def place_politicians(entry, geo, people, namefac, seed, log=print):
    """give every politician in this city one house for their years; reuse unoccupied homes, build one more house only if none is free"""
    city = entry["city"]; rng = seeded(seed, "assign", city, len(people))
    props = entry["properties"]
    houses = [p for p in props.values() if p["type"] == "House"]
    used_ids = {p["lot_index"] for p in props.values()}
    existing = {}
    for h in houses:
        for o in h["politician_residents_history"]: existing[o["name"]] = h
    pid_n = Counter(re.match(r"^[A-Z]+-([A-Z])", p["id"]).group(1) for p in props.values())
    last_n = defaultdict(int)
    for p in props.values():
        k = re.match(r"^[A-Z]+-([A-Z])(\d+)$", p["id"]); last_n[k.group(1)] = max(last_n[k.group(1)], int(k.group(2)))
    def nid(kind):
        last_n[kind] += 1; return f"{entry['code']}-{kind}{last_n[kind]:04d}"
    person_house, created = {}, 0
    for p in sorted(people, key=lambda p: (p["own_from"], p["name"])):
        s, e = p["own_from"], p["own_to"]
        h = existing.get(p["name"])
        if h is not None:
            o = next(o for o in h["politician_residents_history"] if o["name"] == p["name"])
            o["to"] = e                      # frees the home when the politician dies
            person_house[p["name"]] = h["id"]; continue
        desired = max(50_000, p["net_worth"] * rng.uniform(.08, .40))
        cands = []
        for h in houses:
            if h["year_built"] > s: continue
            if any(overlaps(s, e, f, t) for f, t, _ in house_intervals(h)): continue
            cands.append((abs(math.log(max(latent_value({"sqft": h["living_area_sqft"], "tier": h["tier"], "plot_m2": h["plot"]["area_m2"]}, city), 1) / desired)) + rng.uniform(0, .35), h["id"], h))
        if cands: h = min(cands, key=lambda x: (x[0], x[1]))[2]
        else:
            lot = free_lot(entry, geo, used_ids)
            if lot is None: raise RuntimeError(f"{city}: no free lot for a new house")
            used_ids.add(lot["idx"])
            h = add_house(city, lot, rng, nid, props, geo, tier=tier_from_desired(desired, city), year=max(CITY_DATA[city]["founded"] + 4, min(s - rng.randint(1, 3), CURRENT_YEAR - 1)))
            houses.append(h); created += 1
            h["household_size"] = max(1, min(rng.choice([1, 2, 2, 3, 4]), 2 * h["bedrooms"]))
        h["politician_residents_history"].append({"name": p["name"], "from": s, "to": e})
        person_house[p["name"]] = h["id"]; existing[p["name"]] = h
    entry["houses_added_for_politicians_beyond_population_estimate"] = entry.get("houses_added_for_politicians_beyond_population_estimate", 0) + created
    return person_house

def refresh_owners(entry, persons, namefac, seed):
    """live fields: the current owner of every house = its politician resident now / the last, else an ordinary owner"""
    rng = seeded(seed, "owners", entry["city"], CURRENT_YEAR)
    for h in entry["properties"].values():
        if h["type"] != "House": continue
        cur = [o for o in h["politician_residents_history"] if o["from"] <= CURRENT_YEAR and (o["to"] is None or o["to"] >= CURRENT_YEAR)]
        if cur: h["owner"] = cur[-1]["name"]
        elif not h.get("owner") or h["owner"] in {o["name"] for o in h["politician_residents_history"]}:
            h["owner"] = namefac.make(seeded(seed, "own", h["id"]))[0]
    for b in entry["properties"].values():
        if b["type"] == "Business" and not b.get("owner_name"): b["owner_name"] = namefac.make(rng)[0]

def finish_households(entry, seed):
    """make household sizes sum exactly to the city's population"""
    pop = entry["population"]
    houses = [p for p in entry["properties"].values() if p["type"] == "House"]
    rng = seeded(seed, "hh", entry["city"])
    sizes = assign_households(len(houses), pop, [h["bedrooms"] for h in houses], rng)
    for h, s in zip(houses, sizes): h["household_size"] = s
    entry["houses"] = len(houses)
    entry["businesses"] = sum(1 for p in entry["properties"].values() if p["type"] == "Business")
    entry["civic_buildings"] = sum(1 for p in entry["properties"].values() if p["kind"] == "civic")
    entry["government_buildings"] = sum(1 for p in entry["properties"].values() if p["kind"] == "government")

def validate(registry, persons, person_house, by_city):
    prob = []
    for c, e in registry.items():
        tot = sum(p["household_size"] for p in e["properties"].values() if p["type"] == "House")
        if tot != CITY_DATA[c]["pop"]: prob.append(f"{c}: household sizes sum to {tot}, population {CITY_DATA[c]['pop']}")
    houses = {pid: p for e in registry.values() for pid, p in e["properties"].items() if p["type"] == "House"}
    seen = {}
    for e in registry.values():
        for pid, p in e["properties"].items():
            if not p.get("address") or not p.get("description"): prob.append(f"{pid}: missing address/description")
            k = (p["city"], p["street"], p["number"])
            if k in seen: prob.append(f"duplicate address {p['number']} {p['street']}, {p['city']}: {pid} / {seen[k]}")
            seen[k] = pid
            if p["type"] == "House" and p["household_size"] > 2 * p["bedrooms"] and not p["politician_residents_history"]:
                prob.append(f"{pid}: {p['household_size']} people in {p['bedrooms']} bedrooms")
    for c in registry:
        for pr in by_city[c]:
            pid = person_house.get(pr["name"])
            if pid is None: prob.append(f"{pr['name']} has no house"); continue
            if houses[pid]["city"] != pr["city"]: prob.append(f"{pr['name']} housed outside home city")
    for pid, h in houses.items():
        iv = sorted((o["from"], o["to"] if o["to"] is not None else 10 ** 9, o["name"]) for o in h["politician_residents_history"])
        for (f1, t1, n1), (f2, t2, n2) in zip(iv, iv[1:]):
            if f2 <= t1: prob.append(f"{pid}: {n1} ({f1}-{t1}) overlaps {n2} ({f2}-{t2})")
    return prob

def stamp_json(d, persons, person_house, registry):
    houses = {pid: p for e in registry.values() for pid, p in e["properties"].items() if p["type"] == "House"}
    def block(name):
        pr = persons[name]; h = houses[person_house[name]]
        occ = next(o for o in h["politician_residents_history"] if o["name"] == name)
        return {"net_worth": pr["net_worth"], "net_worth_as_of": pr["net_worth_as_of"], "net_worth_components": pr["net_worth_components"],
                "salary": pr["salary"], "birth": pr["birth"],
                "residence": {"property_id": h["id"], "address": f"{h['address']}, {h['city']}, Indiana", "city": h["city"], "state": h["state"],
                              "location": h["location"], "stories": h["stories"], "living_area_sqft": h["living_area_sqft"], "bedrooms": h["bedrooms"],
                              "bathrooms": h["bathrooms_total"], "plot_hectares": h["plot"]["area_hectares"], "estate_class": h["estate_class"],
                              "estate_size": h["estate_size"], "year_built": h["year_built"], "assessed_value": h["assessed_value"],
                              "lived_here_from": occ["from"], "lived_here_until": occ["to"]}}
    for rec in iter_person_records(d):
        if rec.get("name") in persons: rec.update(block(rec["name"]))

# --------------------------------------------------------------------------------------------
# SVG CITY MAPS
# --------------------------------------------------------------------------------------------
KIND_COLOR = {"House": "#c9b79c", "Business": "#e08e2b", "civic": "#3d7ab8", "government": "#7b3fa0", "politician": "#c62828"}
def render_city_svg(entry, geo, cells, path):
    W, H = geo["W"], geo["H"]; pad = 90; fit = min(1.0, 1500.0 / max(W + 2 * pad, H + 2 * pad + 40))
    o = [f'<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad - 40} {W + 2 * pad} {H + 2 * pad + 40}" width="{(W + 2 * pad) * fit:.0f}" height="{(H + 2 * pad + 40) * fit:.0f}" font-family="Helvetica,Arial,sans-serif">',
         f'<title>{html.escape(entry["city"])}, Indiana - address map</title><rect x="{-pad}" y="{-pad - 40}" width="{W + 2 * pad}" height="{H + 2 * pad + 40}" fill="#f7f4ec"/>',
         f'<text x="0" y="{-pad - 10}" font-size="30" font-weight="bold" fill="#2b2b2b">{html.escape(entry["city"])}, {html.escape(entry["state"])}</text>',
         f'<text x="0" y="{-pad + 18}" font-size="16" fill="#555">pop. {entry["population"]:,} · {entry["area_ha"]} ha · {entry["houses"]} houses · {entry["businesses"]} businesses · county: {entry["county"]}</text>']
    minx, miny = geo["minx"], geo["miny"]
    for (cx, cy) in cells:
        o.append(f'<rect x="{(cx - minx) * CELL_M}" y="{(cy - miny) * CELL_M}" width="{CELL_M}" height="{CELL_M}" fill="#e8e2cf" stroke="#ddd5bd" stroke-width="1"/>')
    for s in geo["streets"]:
        if s["orient"] == "NS": o.append(f'<line x1="{s["fixed"]}" y1="{s["from"]}" x2="{s["fixed"]}" y2="{s["to"]}" stroke="#9a9a9a" stroke-width="9" stroke-linecap="butt"/>')
        else: o.append(f'<line x1="{s["from"]}" y1="{s["fixed"]}" x2="{s["to"]}" y2="{s["fixed"]}" stroke="#9a9a9a" stroke-width="9" stroke-linecap="butt"/>')
    lots = {l["idx"]: l for l in geo["lots"]}
    for p in entry["properties"].values():
        l = lots.get(p["lot_index"])
        if not l: continue
        if p["type"] == "House": col = KIND_COLOR["politician"] if p["politician_residents_history"] else KIND_COLOR["House"]
        else: col = KIND_COLOR["Business"] if p["type"] == "Business" else KIND_COLOR.get(p["kind"], "#999")
        wv, dv = (l["w"] * .62, l["d"] * .62) if p["type"] == "House" else (l["w"] * .8, l["d"] * .8)
        o.append(f'<rect x="{l["x"] - wv / 2:.1f}" y="{l["y"] - dv / 2:.1f}" width="{wv:.1f}" height="{dv:.1f}" fill="{col}" stroke="#555" stroke-width=".6"><title>{html.escape(p["address"])} - {html.escape(p.get("name") or p["type"])}</title></rect>')
    for s in geo["ns"]:
        o.append(f'<text x="{s["x_m"]}" y="-8" font-size="13" text-anchor="middle" fill="#555">{html.escape(s["name"])}</text>')
    for s in geo["ew"]:
        o.append(f'<text x="-8" y="{s["y_m"] + 4}" font-size="13" text-anchor="end" fill="#555">{html.escape(s["name"])}</text>')
    lx = 0; ly = H + 36
    for lab, col in (("house", KIND_COLOR["House"]), ("politician home", KIND_COLOR["politician"]), ("business", KIND_COLOR["Business"]), ("civic", KIND_COLOR["civic"]), ("government", KIND_COLOR["government"])):
        o.append(f'<rect x="{lx}" y="{ly - 11}" width="14" height="14" fill="{col}" stroke="#555"/><text x="{lx + 20}" y="{ly}" font-size="14" fill="#333">{lab}</text>'); lx += 150
    o.append("</svg>")
    open(path, "w", encoding="utf-8").write("\n".join(o))

def write_index(folder, registry, map_files):
    rows = []
    for c, fn in map_files.items():
        e = registry[c]
        tag = "capital of the Republic" if e["is_federal_capital_district"] else ("regional capital" if e["is_state_capital"] else "")
        rows.append(f'<tr><td><a href="{fn}">{html.escape(c)}</a></td><td>{html.escape(e["state"])}</td><td>{e["population"]:,}</td><td>{e["area_ha"]}</td><td>{e["houses"]}</td><td>{e["businesses"]}</td><td>{e["civic_buildings"]}</td><td>{e["government_buildings"]}</td><td>{tag}</td></tr>')
    open(os.path.join(folder, "index.html"), "w", encoding="utf-8").write(
        "<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Republic of Indiana - city maps</title>"
        "<style>body{font-family:Helvetica,Arial,sans-serif;margin:24px;color:#2b2b2b}table{border-collapse:collapse}td,th{padding:6px 12px;border-bottom:1px solid #e5e1d6;text-align:left}a{color:#8a2b2b}</style>"
        "<h1>Republic of Indiana - address maps</h1><table><tr><th>City</th><th>Region</th><th>Pop.</th><th>ha</th><th>Houses</th><th>Businesses</th><th>Civic</th><th>Gov.</th><th></th></tr>" + "".join(rows) + "</table>")

# --------------------------------------------------------------------------------------------
# MAIN UPDATE
# --------------------------------------------------------------------------------------------
def _jsonable(o):
    if isinstance(o, (set, tuple)): return list(o)
    raise TypeError(type(o))

def enrich(d, svg, simulator, seed=SCHEMA_SEED, out_maps=None, log=print):
    set_year(d.get("year", CURRENT_YEAR))
    t0 = time.time()
    cells = load_city_cells(svg)
    assert set(cells) == set(CITY_DATA), set(cells) ^ set(CITY_DATA)
    P, tenures, first_year, wins = collect_people(d)
    for n, p in P.items():
        if p.get("home_city") not in CITY_DATA: raise RuntimeError(f"{n}: home_city {p.get('home_city')!r} is not an Indiana city (run the simulator's ideology/religion update first)")
    namefac = NameFactory(load_name_pools(simulator), set(P))
    log(f"Property update for {CURRENT_YEAR}: {len(P)} politicians ...")
    persons = {n: compute_person(n, p, tenures.get(n, []), first_year.get(n), wins, seed) for n, p in P.items()}
    by_city = defaultdict(list)
    for pr in persons.values(): by_city[pr["city"]].append(pr)
    officials = {}
    old = (d.get("property_registry") or {})
    old_cities = old.get("cities") if old.get("info", {}).get("registry_version") == REGISTRY_VERSION else None
    registry, geos, person_house = {}, {}, {}
    for k, c in enumerate(ALL_CITIES, 1):
        t1 = time.time()
        geo = build_city_geometry(c, cells[c])
        for i, lot in enumerate(geo["lots"]): lot["idx"] = i
        if old_cities and c in old_cities:
            entry = old_cities[c]                      # buildings are kept exactly as they were
            new_city = False
        else:
            entry, geo = build_city(c, cells[c], by_city[c], namefac, officials, seed, geo)
            new_city = True
        ph = place_politicians(entry, geo, by_city[c], namefac, seed, log)
        if new_city or entry.get("houses_added_for_politicians_beyond_population_estimate"):
            pass
        finish_households(entry, seed) if new_city or not all(h["household_size"] > 0 for h in entry["properties"].values() if h["type"] == "House") else _recount(entry)
        refresh_owners(entry, persons, namefac, seed)
        registry[c] = entry; geos[c] = geo; person_house.update(ph)
        log(f"  [{k:2d}/{len(ALL_CITIES)}] {c:15s} pop {entry['population']:5d}  houses {entry['houses']:4d} (+{entry.get('houses_added_for_politicians_beyond_population_estimate', 0):3d} extra)  "
            f"biz {entry['businesses']:3d}  civic {entry['civic_buildings']:2d}  gov {entry['government_buildings']:2d}  {time.time() - t1:4.1f}s")
    if out_maps:
        os.makedirs(out_maps, exist_ok=True); map_files = {}
        for c in ALL_CITIES:
            fn = f"{CODES[c]}_{c.replace(' ', '_')}.svg"
            render_city_svg(registry[c], geos[c], cells[c], os.path.join(out_maps, fn)); registry[c]["map_file"] = f"{out_maps}/{fn}"; map_files[c] = fn
        write_index(out_maps, registry, map_files)
    problems = validate(registry, persons, person_house, by_city)
    if problems: raise RuntimeError("validation failed: " + "; ".join(problems[:10]))
    log("Validation passed: one house per politician in their home city; no house ever holds two politicians at once; household sizes match every city's population.")
    stamp_json(d, persons, person_house, registry)
    d["property_registry"] = {"info": {"registry_version": REGISTRY_VERSION, "generated_for_year": CURRENT_YEAR, "seed": seed, "script": "indiana_property_builder.py",
        "scale": "1 SVG cell = 1 WorldBox zone (8x8 tiles) = 1 hectare = 100 m x 100 m; populations are WorldBox populations",
        "address_scheme": "Per-city grid with named north-south avenues and east-west streets every 200 m.  Number = 100 x (block index) + 2 x position in the block + 2 (+1 on the south/east side).",
        "notes": ["Indiana has no party registration; see Indiana_Simulator.py for how real 2024 county results became the registration baseline.",
                  "Salaries follow real pay for the equivalent office (constant dollars).",
                  "Home values scale from each city's real median home value (Zillow/ACS, approximate).",
                  "Buildings are generated once and kept; later runs only add homes for new politicians and free the homes of the dead.",
                  "Hospital and university names are real; businesses and ordinary residents are fictional."]},
        "cities": registry}
    log(f"Property update finished in {time.time() - t0:.0f}s")
    return registry, persons

def _recount(entry):
    entry["houses"] = sum(1 for p in entry["properties"].values() if p["type"] == "House")
    entry["businesses"] = sum(1 for p in entry["properties"].values() if p["type"] == "Business")
    entry["civic_buildings"] = sum(1 for p in entry["properties"].values() if p["kind"] == "civic")
    entry["government_buildings"] = sum(1 for p in entry["properties"].values() if p["kind"] == "government")
    pop = entry["population"]; houses = [p for p in entry["properties"].values() if p["type"] == "House"]
    tot = sum(h["household_size"] for h in houses)
    rng = seeded("fix", entry["city"], len(houses))
    guard = 0
    while tot != pop and guard < 100000:                      # a newly built house takes people from the others, so totals always match the population
        h = rng.choice(houses); guard += 1
        if tot > pop and h["household_size"] > 1 and not h["politician_residents_history"]: h["household_size"] -= 1; tot -= 1
        elif tot < pop and h["household_size"] < 2 * h["bedrooms"]: h["household_size"] += 1; tot += 1
        elif tot > pop and h["household_size"] > 1: h["household_size"] -= 1; tot -= 1

def update_history_file(path, svg="Indiana_Cities.svg", terrain=None, simulator="Indiana_Simulator.py", seed=SCHEMA_SEED, out_maps=None, log=print, regenerate=False):
    """JSON UPDATER (no elections): refresh wealth / salary / birthplace and give every politician an UNOCCUPIED home.
    Existing buildings are never rebuilt.  regenerate=True is accepted for compatibility with the NorCal simulator but is ignored."""
    d = json.load(open(path, encoding="utf-8"))
    enrich(d, svg, simulator, seed=seed, out_maps=out_maps, log=log)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(d, f, indent=4, ensure_ascii=False, default=_jsonable)
    os.replace(tmp, path)
    return d

def stats_report(persons, log=print):
    nws = sorted(p["net_worth"] for p in persons.values())
    if nws: log(f"Net worth: median {money(nws[len(nws) // 2])}, 10th pct {money(nws[len(nws) // 10])}, 90th pct {money(nws[len(nws) * 9 // 10])}, max {money(nws[-1])}")

def main():
    ap = argparse.ArgumentParser(description="Indiana property & wealth builder (updates Indiana.json in place; never touches elections)")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--json", default=os.path.join(here, "Indiana.json"))
    ap.add_argument("--svg", default=os.path.join(here, "Indiana_Cities.svg"))
    ap.add_argument("--simulator", default=os.path.join(here, "Indiana_Simulator.py"))
    ap.add_argument("--out-maps", default=None)
    ap.add_argument("--seed", type=int, default=SCHEMA_SEED)
    a = ap.parse_args()
    d = update_history_file(a.json, svg=a.svg, simulator=a.simulator, seed=a.seed, out_maps=a.out_maps)
    nws = sorted(p.get("net_worth", 0) for p in d["politicians"].values())
    if nws: print(f"Done. {len(nws)} politicians; median net worth {money(nws[len(nws) // 2])}")

if __name__ == "__main__":
    main()
