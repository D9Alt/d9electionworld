# Republic of Oregon election simulator - generated from the NorCal simulator system for the Oregon WorldBox world.
import random
import json
import argparse
import os
import tempfile
# Embedded religion data and city-weighted assignment logic.
# ============================================================
# REPUBLIC OF OREGON - OREGON WORLDBOX WORLD
# Built from the user's Oregon WorldBox map (map.wbox): 42 cities, 7 kingdoms
# (kingdoms act as the republic's "states"), populations = living citizens.
# ============================================================
# Religious makeup of every city, as raw head-counts that sum to the city's
# population.  Tradition shares follow Pew Religious Landscape / PRRI-style
# Oregon profiles for each city's community type (Rio Grande Valley and border
# towns heavily Catholic, East Oregon / Panhandle Baptist and non-denominational,
# metro areas and college towns with large unaffiliated shares).
# city, state, population, [Baptist, Catholic, Methodist, Non-denominational, Other Faith, Unaffiliated], attendance percent
RELIGION_ROWS = [('Seaside', 'Clatsop', 222, [22, 56, 22, 33, 22, 67], 35), ('Astoria', 'Clatsop', 221, [22, 55, 22, 33, 22, 67], 35), ('Clatsankie', 'Clatsop', 99, [10, 25, 10, 15, 10, 29], 35), ('Vernonia', 'Clatsop', 262, [26, 66, 26, 39, 26, 79], 35), ('Portland', 'Willamette', 220, [22, 55, 22, 33, 22, 66], 35), ('McMinnville', 'Willamette', 74, [7, 18, 7, 11, 7, 24], 35), ('Tillamook', 'Clatsop', 268, [27, 67, 27, 40, 27, 80], 35), ('Salem', 'Willamette', 739, [74, 185, 74, 111, 74, 221], 35), ('Albany', 'Willamette', 535, [54, 134, 54, 80, 54, 159], 35), ('Oregon City', 'Willamette', 454, [45, 114, 45, 68, 45, 137], 35), ('Gresham', 'Columbia', 262, [26, 66, 26, 39, 26, 79], 35), ('Lincoln City', 'Clatsop', 226, [23, 56, 23, 34, 23, 67], 35), ('Corvallis', 'Coos', 154, [15, 38, 15, 23, 15, 48], 35), ('Hood River', 'Columbia', 202, [20, 50, 20, 30, 20, 62], 35), ('Newport', 'Coos', 77, [8, 19, 8, 12, 8, 22], 35), ('Eugene', 'Willamette', 788, [79, 197, 79, 118, 79, 236], 35), ('The Dalles', 'Columbia', 416, [42, 104, 42, 62, 42, 124], 35), ('Boardman', 'Columbia', 536, [54, 134, 54, 80, 54, 160], 35), ('Florence', 'Coos', 116, [12, 29, 12, 17, 12, 34], 35), ('Coos Bay', 'Coos', 89, [9, 22, 9, 13, 9, 27], 35), ('Hermiston', 'Wallowa', 504, [50, 126, 50, 76, 50, 152], 35), ('La Grande', 'Wallowa', 781, [78, 195, 78, 117, 78, 235], 35), ('Pendleton', 'Wallowa', 537, [54, 134, 54, 81, 54, 160], 35), ('Milton Freewater', 'Wallowa', 388, [39, 97, 39, 58, 39, 116], 35), ('Gold Beach', 'Coos', 154, [15, 38, 15, 23, 15, 48], 35), ('Brookings', 'Coos', 312, [31, 78, 31, 47, 31, 94], 35), ('Wallowa', 'Wallowa', 406, [41, 102, 41, 61, 41, 120], 35), ('Baker City', 'Harney', 481, [48, 120, 48, 72, 48, 145], 35), ('Medford', 'Klamath', 265, [26, 66, 26, 40, 26, 81], 35), ('Madras', 'Columbia', 688, [69, 172, 69, 103, 69, 206], 35), ('Grants Pass', 'Klamath', 254, [25, 64, 25, 38, 25, 77], 35), ('Ontario', 'Harney', 772, [77, 193, 77, 116, 77, 232], 35), ('Bend', 'Klamath', 499, [50, 125, 50, 75, 50, 149], 35), ('Redmond', 'Willamette', 324, [32, 81, 32, 49, 32, 98], 35), ('Ashland', 'Klamath', 110, [11, 28, 11, 16, 11, 33], 35), ('Prineville', 'Klamath', 343, [34, 86, 34, 51, 34, 104], 35), ('Klamath Falls', 'Klamath', 156, [16, 39, 16, 23, 16, 46], 35), ('New Pine Creek', 'Harney', 482, [48, 120, 48, 72, 48, 146], 35), ('John Day', 'Harney', 292, [29, 73, 29, 44, 29, 88], 35), ('Jordan Valley', 'Harney', 280, [28, 70, 28, 42, 28, 84], 35), ('Burns', 'Harney', 211, [21, 53, 21, 32, 21, 63], 35), ('Fields', 'Harney', 210, [21, 52, 21, 32, 21, 63], 35)]
RELIGION_NAMES = ('Baptist', 'Catholic', 'Methodist', 'Non-denominational', 'Other Faith', 'Unaffiliated')
RELIGIOUS_MAKEUP = {}
for city,state,pop,counts,att in RELIGION_ROWS:
    # Store religion makeup as raw headcounts, not percentages.
    entry = {'population': pop, 'attendance': att}
    entry.update({name: counts[i] for i, name in enumerate(RELIGION_NAMES)})
    RELIGIOUS_MAKEUP.setdefault(state,{})[city] = entry
RELIGIOUS_PATTERNS = {'Metroplex': 'Dallas (Unaffiliated plurality, 27%); Arlington (Unaffiliated plurality, 25%); Grand Prairie (Unaffiliated plurality, 25%); Wichita Falls (Baptist plurality, 31%); Fort Worth (Unaffiliated plurality, 26%); Grapevine (Non-denominational plurality, 23%); Frisco (Unaffiliated plurality, 25%); Garland (Unaffiliated plurality, 23%); Plano (Unaffiliated plurality, 24%).', 'Longhorn': 'Victoria (Catholic plurality, 31%); College Station (Unaffiliated plurality, 32%); San Angelo (Baptist plurality, 33%); Eagle Pass (Catholic plurality, 75%); Austin (Unaffiliated plurality, 31%); Waco (Baptist plurality, 41%); Killeen (Unaffiliated plurality, 23%).', 'Rio Grande': 'Corpus Christi (Catholic plurality, 49%); San Antonio (Catholic plurality, 51%); Brownsville (Catholic plurality, 73%); McAllen (Catholic plurality, 75%); Uvalde (Catholic plurality, 70%); Laredo (Catholic plurality, 78%); Padre Island (Catholic plurality, 31%).', 'Bayou Sabine': 'Beaumont (Catholic plurality, 31%); Houston (Unaffiliated plurality, 23%); Vidor (Baptist plurality, 40%); Palestine (Baptist plurality, 37%); Tyler (Baptist plurality, 37%); Galveston (Catholic plurality, 30%).', 'Amarillo': 'Odessa (Baptist plurality, 33%); Abilene (Baptist plurality, 34%); Lubbock (Baptist plurality, 36%); Amarillo (Baptist plurality, 32%); Mineral Wells (Baptist plurality, 35%); Cactus (Catholic plurality, 72%).', 'Chihuahua': 'El Paso (Catholic plurality, 64%); Marfa (Catholic plurality, 63%); Fort Stockton (Catholic plurality, 65%); Redford (Catholic plurality, 75%); Midland (Baptist plurality, 34%); Del Rio (Catholic plurality, 67%).', 'French Autonomous Region': 'Paris (Baptist plurality, 38%).'}
CITY_PAIRS = [(city,state) for city,state,*_ in RELIGION_ROWS]
CITY_TO_RELIGION = {city: RELIGIOUS_MAKEUP[state][city] for city,state,*_ in RELIGION_ROWS}
CITY_TO_STATE_RELIGION = {city: state for city,state,*_ in RELIGION_ROWS}
def random_city_state():
    return random.choice(CITY_PAIRS)
def random_city_in_state(state):
    choices = [city for city,s in CITY_PAIRS if s == state]
    return random.choice(choices) if choices else None
def clean_unknown(value, label):
    if value is None:
        return None
    value = str(value).strip()
    if not value or value.lower() in {label.lower(), 'unknown', 'n/a', 'none'}:
        return None
    return value
def assign_city_and_religion(person):
    """Assign permanent geography and a permanent religion exactly once.
    Religion is write-once.  Once a valid religion has been recorded, the
    locked value is treated as authoritative and is restored if a duplicate
    historical record disagrees.  Existing save files without a lock are
    locked to their current valid religion without changing it.
    """
    if not isinstance(person, dict):
        return person
    city = clean_unknown(person.get('home_city'), 'Unknown city')
    state = clean_unknown(person.get('home_state'), 'Unknown state')
    if city in CITY_TO_STATE_RELIGION:
        state = CITY_TO_STATE_RELIGION[city]
    elif state in {s for _,s in CITY_PAIRS}:
        city = city if (city,state) in CITY_PAIRS else random_city_in_state(state)
    else:
        city,state = random_city_state()
    if not city or not state:
        city,state = random_city_state()
    person['home_city'] = city
    person['home_state'] = state
    locked = person.get('religion_locked_value')
    if locked in RELIGION_NAMES:
        chosen = locked
    elif person.get('religion') in RELIGION_NAMES:
        chosen = person['religion']
    else:
        m = RELIGIOUS_MAKEUP[state][city]
        chosen = random.choices(RELIGION_NAMES, [m[x] for x in RELIGION_NAMES], k=1)[0]
    person['religion'] = chosen
    person['religion_locked'] = True
    person['religion_locked_value'] = chosen
    return person
import html
# ============================================================
# IDEOLOGY MODEL
# ============================================================
#
# Ideology is a deterministic simulation attribute.  It is deliberately
# separate from election mechanics so adding ideology does not silently
# rewrite historical election results.
#
# City PVI reference (Oregon):
# - Each value is the city's Republican share of the two-party vote on a 0-100
#   rightward scale, built from the 2024 presidential returns of the real
#   county each city sits in (Oregon Secretary of State / AP county margins),
#   adjusted toward the city's own partisanship where the city differs sharply
#   from its county (e.g. Houston vs Harris County, College Station vs Brazos).
# - There is no Weaverville-style hub city in Oregon: the hub boost is disabled.
#
CITY_PVI_REFERENCE = {'Seaside': 49, 'Astoria': 49, 'Clatsankie': 62, 'Vernonia': 60, 'Portland': 26, 'McMinnville': 54, 'Tillamook': 61, 'Salem': 25, 'Albany': 49, 'Oregon City': 58, 'Gresham': 62, 'Lincoln City': 63, 'Corvallis': 40, 'Hood River': 49, 'Newport': 60, 'Eugene': 31, 'The Dalles': 55, 'Boardman': 58, 'Florence': 59, 'Coos Bay': 49, 'Hermiston': 60, 'La Grande': 63, 'Pendleton': 49, 'Milton Freewater': 51, 'Gold Beach': 62, 'Brookings': 61, 'Wallowa': 55, 'Baker City': 64, 'Medford': 52, 'Madras': 48, 'Grants Pass': 54, 'Ontario': 51, 'Bend': 49, 'Redmond': 57, 'Ashland': 54, 'Prineville': 52, 'Klamath Falls': 50, 'New Pine Creek': 48, 'John Day': 63, 'Jordan Valley': 56, 'Burns': 63, 'Fields': 56}

IDEOLOGY_ISSUES = [
    ("Abortion", "social"),
    ("Same Sex Marriage", "social"),
    ("Transgender Rights", "social"),
    ("Firearms", "social"),
    ("Hate Speech", "social"),
    ("Freedom of Religion", "social"),
    ("Family Values", "social"),
    ("Euthanasia", "social"),
    ("Death Penalty", "social"),
    ("Education & School Choice", "social"),
    ("Taxes & Spending", "economic"),
    ("Healthcare", "economic"),
    ("Labor & Unions", "economic"),
    ("Business Regulation", "economic"),
    ("Social Safety Net", "economic"),
    ("Defense & Military", "foreign"),
    ("Immigration", "foreign"),
    ("International Trade", "foreign"),
    ("Alliances & International Institutions", "foreign"),
    ("Foreign Intervention", "foreign"),
]
IDEOLOGY_ISSUE_OFFSETS = {'Abortion': 6, 'Same Sex Marriage': 4, 'Transgender Rights': 5, 'Firearms': 7, 'Hate Speech': -2, 'Freedom of Religion': 2, 'Family Values': 7, 'Euthanasia': 4, 'Death Penalty': 3, 'Education & School Choice': 2, 'Taxes & Spending': 2, 'Healthcare': 0, 'Labor & Unions': 3, 'Business Regulation': 5, 'Social Safety Net': 4, 'Defense & Military': 3, 'Immigration': 4, 'International Trade': 1, 'Alliances & International Institutions': -1, 'Foreign Intervention': 1}
# Higher = more right/conservative for every issue and category.
IDEOLOGY_PARTY_BASELINES = {
    "Democrat": {"social": 25.0, "economic": 30.0, "foreign": 35.0},
    "Republican": {"social": 75.0, "economic": 70.0, "foreign": 65.0},
}
IDEOLOGY_RELIGION_BASELINES = {
    "Baptist": {"social": 74.0, "economic": 60.0, "foreign": 65.0},
    "Catholic": {"social": 62.0, "economic": 52.0, "foreign": 52.0},
    "Methodist": {"social": 55.0, "economic": 52.0, "foreign": 52.0},
    "Non-denominational": {"social": 72.0, "economic": 62.0, "foreign": 64.0},
    "Other Faith": {"social": 45.0, "economic": 46.0, "foreign": 46.0},
    "Unaffiliated": {"social": 36.0, "economic": 42.0, "foreign": 42.0},
}
IDEOLOGY_CLASS_BANDS = (
    (0, 14, "far left"),
    (15, 29, "left"),
    (30, 44, "centre left"),
    (45, 54, "centrist"),
    (55, 69, "centre right"),
    (70, 84, "right"),
    (85, 100, "far right"),
)
# ------------------------------------------------------------
# WEAVERVILLE: HUB OF SOLID / FAR-RIGHT REPUBLICAN POLITICS
# ------------------------------------------------------------
# Weaverville is the republic's undisputed centre of right-wing politics.
# Its PVI (see CITY_PVI_REFERENCE) is the highest in the republic, and
# Republicans who call Weaverville home receive an extra, deterministic
# rightward push on every dimension.  The push varies per person (a stored
# true-random roll, so it never changes on reload) which yields a mix of solid
# "right" (70-84) and "far right" (85-100) politicians, with far right the
# clear majority.  Democrats from Weaverville are NOT pushed rightward beyond
# the small effect of the city's PVI.
WEAVERVILLE_HUB_CITY = "__no_hub_city__"  # Oregon has no hub city; boost disabled
WEAVERVILLE_REPUBLICAN_BOOST = {"social": 22.0, "economic": 22.0, "foreign": 22.0}
WEAVERVILLE_BOOST_RANGE = (0.60, 1.30)  # multiplier on the boost, per person
# ------------------------------------------------------------
# TRUE RANDOMNESS (rolled once per politician, then stored permanently)
# ------------------------------------------------------------
# Every individual variation in an ideology profile is a genuinely random
# draw from the operating system's entropy source (random.SystemRandom, which
# is NOT affected by random.seed()).  The draws are rolled ONCE per politician
# and saved in that politician's "ideology_rolls" record, so a politician's
# ideology never shifts when the file is re-saved or the updater is re-run.
# Politicians without stored rolls (new or older records) get fresh rolls.
IDEOLOGY_DIMENSION_JITTER = 5.0   # +/- random shift per dimension, per person
IDEOLOGY_ISSUE_JITTER = 4.0       # +/- random shift per issue, per person
# Partisan "intensity": most people are NOT centrists.  Each politician gets a
# random (stored) intensity that decides whether they are a moderate (centre
# left / centre right), a solid partisan (left / right) or a far partisan (far
# left / far right).  IDEOLOGY_INTENSITY_MIX is the share of each group within
# a party; IDEOLOGY_INTENSITY_SHIFT is how many points (toward the party's
# extreme: right for Republicans, left for Democrats) each group is pushed,
# drawn uniformly from the (low, high) range.  Tune these to taste.
IDEOLOGY_INTENSITY_MIX = (("moderate", 0.36), ("solid", 0.50), ("far", 0.14))
IDEOLOGY_INTENSITY_SHIFT = {
    "Republican": {"moderate": (-8.0, 4.0),  "solid": (5.0, 19.0), "far": (20.0, 34.0)},
    "Democrat":   {"moderate": (-7.0, 7.0),  "solid": (8.0, 22.0), "far": (23.0, 36.0)},
}
_TRUE_RANDOM = random.SystemRandom()
def _ensure_ideology_rolls(person):
    """Return the person's stored random rolls, creating any that are missing."""
    rolls = {}
    dims = rolls.get("dimensions")
    if not isinstance(dims, dict):
        dims = {}
    for dimension in ("social", "economic", "foreign"):
        if not isinstance(dims.get(dimension), (int, float)):
            dims[dimension] = round(
                _TRUE_RANDOM.uniform(-IDEOLOGY_DIMENSION_JITTER, IDEOLOGY_DIMENSION_JITTER), 4
            )
    issues = rolls.get("issues")
    if not isinstance(issues, dict):
        issues = {}
    for issue, _category in IDEOLOGY_ISSUES:
        if not isinstance(issues.get(issue), (int, float)):
            issues[issue] = round(
                _TRUE_RANDOM.uniform(-IDEOLOGY_ISSUE_JITTER, IDEOLOGY_ISSUE_JITTER), 4
            )
    hub = round(_TRUE_RANDOM.random(), 6)
    intensity = rolls.get("intensity")
    if not isinstance(intensity, dict):
        intensity = {}
    for key in ("group", "within"):
        if not isinstance(intensity.get(key), (int, float)):
            intensity[key] = round(_TRUE_RANDOM.random(), 6)
    rolls = {
        "dimensions": dims,
        "issues": issues,
        "regional_boost": hub,
        "intensity": intensity,
    }
    return rolls
def _intensity_shift(party, intensity):
    """Points to push a person toward their party's extreme (stored random rolls)."""
    group_roll = float(intensity["group"])
    cumulative = 0.0
    group = IDEOLOGY_INTENSITY_MIX[-1][0]
    for name, share in IDEOLOGY_INTENSITY_MIX:
        cumulative += share
        if group_roll < cumulative:
            group = name
            break
    low, high = IDEOLOGY_INTENSITY_SHIFT[party][group]
    return low + (high - low) * float(intensity["within"])
def _weaverville_hub_multiplier(unit):
    """Map a stored random 0-1 roll to the Weaverville boost multiplier."""
    low, high = WEAVERVILLE_BOOST_RANGE
    return low + (high - low) * float(unit)
def ideology_classification(score):
    score = max(0, min(100, int(round(score))))
    for low, high, label in IDEOLOGY_CLASS_BANDS:
        if low <= score <= high:
            return label
    return "centrist"
def city_pvi_score(city):
    """Return a 0-100 rightward city PVI-style score."""
    if city in CITY_PVI_REFERENCE:
        return float(CITY_PVI_REFERENCE[city])
    return 50.0
def calculate_ideology(person):
    """Create a deterministic ideology profile from party, city PVI and religion.
    Party is intentionally the dominant factor.  City PVI matters somewhat,
    while religion is especially influential on social issues.  The resulting
    values are simulation estimates, not claims about real-world individuals.
    """
    party = person.get("party")
    if party not in IDEOLOGY_PARTY_BASELINES:
        party = "Democrat" if str(party).lower().startswith("dem") else "Republican"
    religion = person.get("religion")
    if religion not in IDEOLOGY_RELIGION_BASELINES:
        religion = "Non-denominational"
    rolls = _ensure_ideology_rolls(person)
    pvi = city_pvi_score(person.get("home_city"))
    is_hub_republican = (
        party == "Republican" and person.get("home_city") == WEAVERVILLE_HUB_CITY
    )
    party_sign = 1.0 if party == "Republican" else -1.0
    intensity_shift = _intensity_shift(party, rolls["intensity"])
    dimensions = {}
    for dimension in ("social", "economic", "foreign"):
        party_value = IDEOLOGY_PARTY_BASELINES[party][dimension]
        religion_value = IDEOLOGY_RELIGION_BASELINES[religion][dimension]
        if dimension == "social":
            # Religion has more weight on social issues.
            value = 0.70 * party_value + 0.10 * pvi + 0.20 * religion_value
        else:
            value = 0.75 * party_value + 0.15 * pvi + 0.10 * religion_value
        # Genuine per-person random variation (rolled once, then stored).
        value += rolls["dimensions"][dimension]
        if is_hub_republican:
            value += (
                WEAVERVILLE_REPUBLICAN_BOOST[dimension]
                * _weaverville_hub_multiplier(rolls["regional_boost"])
            )
        else:
            # Random partisan intensity: moderate / solid / far.
            value += party_sign * intensity_shift
        dimensions[dimension] = int(round(max(0, min(100, value))))
    issue_scores = {}
    for issue, dimension in IDEOLOGY_ISSUES:
        score = dimensions[dimension] + IDEOLOGY_ISSUE_OFFSETS[issue]
        score += rolls["issues"][issue]
        issue_scores[issue] = int(round(max(0, min(100, score))))
    # Overall score = the plain average of the social, economic and foreign
    # scores (each counted equally).
    overall = (
        dimensions["social"] + dimensions["economic"] + dimensions["foreign"]
    ) / 3.0
    overall = int(round(max(0, min(100, overall))))
    return {
        "overall": overall,
        "classification": ideology_classification(overall),
        "social": dimensions["social"],
        "economic": dimensions["economic"],
        "foreign": dimensions["foreign"],
        "city_pvi": round(pvi, 2),
        "issues": issue_scores,
    }
def apply_ideology(person):
    """Attach/recalculate the permanent deterministic ideology profile."""
    if isinstance(person, dict) and person.get("name"):
        person.pop("ideology_rolls", None)  # rolls are never saved to the JSON
        existing = person.get("ideology")
        valid = (
            isinstance(existing, dict)
            and isinstance(existing.get("issues"), dict)
            and all(
                isinstance(existing["issues"].get(issue), int)
                and 0 <= existing["issues"][issue] <= 100
                for issue, _category in IDEOLOGY_ISSUES
            )
        )
        if not valid:
            person["ideology"] = calculate_ideology(person)
            person.pop("ideology_rolls", None)
    return person
def ensure_ideology_data(history_data):
    """Populate ideology for every canonical politician, living or deceased.
    Derived candidate indexes receive the same profile.  Historical election
    records get a lightweight profile reference rather than another copy of
    all 20 issue names, keeping the expanded JSON compact.
    """
    history_data["city_registration"] = CITY_DATA
    history_data["registration_model"] = REGISTRATION_MODEL
    history_data["ideology_schema"] = {
        "version": 3,
        "intensity_mix": {name: share for name, share in IDEOLOGY_INTENSITY_MIX},
        "scale": "0-100; higher means more right",
        "issue_scale": "every issue score is an integer from 0 to 100; higher means more right",
        "overall_method": "plain average of the social, economic and foreign scores",
        "randomness": (
            "Per-person variation is rolled once from OS entropy "
            "(random.SystemRandom); only the resulting 0-100 scores are saved"
        ),
        "classification_bands": [
            {"min": low, "max": high, "label": label}
            for low, high, label in IDEOLOGY_CLASS_BANDS
        ],
        "issue_order": [issue for issue, _ in IDEOLOGY_ISSUES],
        "issue_categories": {
            category: [issue for issue, cat in IDEOLOGY_ISSUES if cat == category]
            for category in ("social", "economic", "foreign")
        },
        "source_weights": {
            "party": "dominant",
            "city_pvi": "secondary",
            "religion": "secondary; strongest on social issues",
        },
        "registration_method": (
            REGISTRATION_MODEL["method"]
        ),
    }
    history_data["city_pvi"] = {
        city: round(score, 2) for city, score in CITY_PVI_REFERENCE.items()
    }
    politicians = history_data.setdefault("politicians", {})
    for person in politicians.values():
        if isinstance(person, dict):
            apply_ideology(person)
    # The flat candidate registry is rebuilt by rebuild_master_history().
    for person in history_data.get("all_candidates", {}).values():
        if not isinstance(person, dict):
            continue
        registry = politicians.get(person.get("name"))
        if registry:
            person["ideology_profile_id"] = registry.get("name")
            person["ideology"] = registry.get("ideology")
    # Current officeholders and presidential records are convenient direct
    # views; keep them synchronized with the canonical registry.
    for store_name in ("representatives", "governors", "senators"):
        for person in history_data.get(store_name, {}).values():
            if not isinstance(person, dict):
                continue
            registry = politicians.get(person.get("name"))
            if registry:
                person["ideology_profile_id"] = registry.get("name")
                person["ideology"] = registry.get("ideology")
    for key in ("president", "vice_president"):
        person = history_data.get(key)
        if isinstance(person, dict):
            registry = politicians.get(person.get("name"))
            if registry:
                person["ideology_profile_id"] = registry.get("name")
                person["ideology"] = registry.get("ideology")
    # Election-history candidates carry only the stable profile reference.
    for races in history_data.get("election_history", {}).values():
        for race in races:
            for candidate in race.get("candidates", []):
                if not isinstance(candidate, dict):
                    continue
                name = candidate.get("name")
                if name in politicians:
                    candidate["ideology_profile_id"] = name
    return history_data
# ============================================================
# SETTINGS
# ============================================================
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Oregon.json")
STARTING_YEAR = 2026
RETIREMENT_DEATH_START_AGE = 80
RETIREMENT_DEATH_CERTAIN_AGE = 110
RETIREMENT_DEATH_MAX_PROBABILITY = 0.99
# ============================================================
# REPUBLIC OF OREGON
# FIXED CITY POPULATIONS AND VOTER REGISTRATION BASELINES
# ============================================================
# Voter registration baselines.  Oregon does NOT register voters by party, so each
# city's Republican / Democratic / independent counts are modeled from real data:
#   * two-party lean  = 2024 presidential result of the city's real county
#                       (Oregon SOS / AP margins), adjusted for city-vs-county gaps;
#   * independents    = movable voters, larger in swing-leaning cities, college
#                       towns and big metros, smaller in lopsided cities.
# Every city's three counts sum exactly to its WorldBox population.
CITY_DATA = {'Clatsop': {'Seaside': {'population': 222, 'independents': 53}, 'Astoria': {'population': 221, 'independents': 53}, 'Clatsankie': {'population': 99, 'independents': 24}, 'Vernonia': {'population': 262, 'independents': 63}, 'Tillamook': {'population': 268, 'independents': 64}, 'Lincoln City': {'population': 226, 'independents': 54}}, 'Willamette': {'Portland': {'population': 220, 'independents': 53}, 'McMinnville': {'population': 74, 'independents': 18}, 'Salem': {'population': 739, 'independents': 177}, 'Albany': {'population': 535, 'independents': 128}, 'Oregon City': {'population': 454, 'independents': 109}, 'Eugene': {'population': 788, 'independents': 189}, 'Redmond': {'population': 324, 'independents': 78}}, 'Columbia': {'Gresham': {'population': 262, 'independents': 63}, 'Hood River': {'population': 202, 'independents': 48}, 'The Dalles': {'population': 416, 'independents': 100}, 'Boardman': {'population': 536, 'independents': 129}, 'Madras': {'population': 688, 'independents': 165}}, 'Coos': {'Corvallis': {'population': 154, 'independents': 37}, 'Newport': {'population': 77, 'independents': 18}, 'Florence': {'population': 116, 'independents': 28}, 'Coos Bay': {'population': 89, 'independents': 21}, 'Gold Beach': {'population': 154, 'independents': 37}, 'Brookings': {'population': 312, 'independents': 75}}, 'Wallowa': {'Hermiston': {'population': 504, 'independents': 121}, 'La Grande': {'population': 781, 'independents': 187}, 'Pendleton': {'population': 537, 'independents': 129}, 'Milton Freewater': {'population': 388, 'independents': 93}, 'Wallowa': {'population': 406, 'independents': 97}}, 'Harney': {'Baker City': {'population': 481, 'independents': 115}, 'Ontario': {'population': 772, 'independents': 185}, 'New Pine Creek': {'population': 482, 'independents': 116}, 'John Day': {'population': 292, 'independents': 70}, 'Jordan Valley': {'population': 280, 'independents': 67}, 'Burns': {'population': 211, 'independents': 51}, 'Fields': {'population': 210, 'independents': 50}}, 'Klamath': {'Medford': {'population': 265, 'independents': 64}, 'Grants Pass': {'population': 254, 'independents': 61}, 'Bend': {'population': 499, 'independents': 120}, 'Ashland': {'population': 110, 'independents': 26}, 'Prineville': {'population': 343, 'independents': 82}, 'Klamath Falls': {'population': 156, 'independents': 37}}}

# Registration is a simulation estimate, not an official Oregon party roll.
# Use the same enrollment assumption in every city, without religion or party
# affecting eligibility. Preserve each city's target two-party lean after the
# neutral independent split, rather than silently pulling every city to 50/50.
MODELED_ENROLLMENT_RATE = 0.663
REGISTRATION_MODEL = {'version': 2, 'official_party_registration': False, 'state_has_party_registration': True, 'modeled_enrollment_rate': 0.663, 'assumed_adult_share': 0.78, 'assumed_adult_enrollment': 0.85, 'reference_party_shares': {'Democrat': 0.3, 'Republican': 0.3, 'Other': 0.4}, 'sources': [{'note': 'Fictional affiliation assumptions, no election data.'}], 'method': 'Dated statewide registration shares calibrated to the saved world population; local affiliation is a smoothed game estimate, not official city records. Adult share and adult enrollment are assumptions. Voting preference is modeled separately.', 'other_definition': 'Unaffiliated and minor-party registrations combined; not all are Independent Party members.', 'election_method': 'Separate city voting-preference buckets preserve local partisan lean with neutral independents; affiliation is not treated as a guaranteed vote.'}
REGISTRATION_REPUBLICAN_SHARES = {'Seaside': 0.5, 'Astoria': 0.5, 'Clatsankie': 0.5, 'Vernonia': 0.5, 'Tillamook': 0.5, 'Lincoln City': 0.5, 'Portland': 0.5, 'McMinnville': 0.5, 'Salem': 0.5, 'Albany': 0.5, 'Oregon City': 0.5, 'Eugene': 0.5, 'Redmond': 0.5, 'Gresham': 0.5, 'Hood River': 0.5, 'The Dalles': 0.5, 'Boardman': 0.5, 'Madras': 0.5, 'Corvallis': 0.5, 'Newport': 0.5, 'Florence': 0.5, 'Coos Bay': 0.5, 'Gold Beach': 0.5, 'Brookings': 0.5, 'Hermiston': 0.5, 'La Grande': 0.5, 'Pendleton': 0.5, 'Milton Freewater': 0.5, 'Wallowa': 0.5, 'Baker City': 0.5, 'Ontario': 0.5, 'New Pine Creek': 0.5, 'John Day': 0.5, 'Jordan Valley': 0.5, 'Burns': 0.5, 'Fields': 0.5, 'Medford': 0.5, 'Grants Pass': 0.5, 'Bend': 0.5, 'Ashland': 0.5, 'Prineville': 0.5, 'Klamath Falls': 0.5}
REGISTRATION_OTHER_SHARE = 0.4
def modeled_city_registration(data, republican_share, affiliation_share=None):
    population = data["population"]
    registered = round(population * MODELED_ENROLLMENT_RATE)
    other = round(registered * REGISTRATION_OTHER_SHARE)
    republican = round((registered-other) * (affiliation_share if affiliation_share is not None else 0.5))
    # These separate buckets feed the existing Python election engine.
    lean = max(0., min(1., republican_share/100))
    independent = round(registered * min(.24, 2*min(lean,1-lean)))
    voting_republicans = max(0, min(registered-independent, round(registered*lean-independent/2)))
    return {"population": population, "registered_voters": registered,
        "not_in_modeled_electorate": population-registered,
        "registered_democrats": registered-other-republican,
        "registered_republicans": republican, "independents": other,
        "registration_is_modeled": True,
        "election_democrats": registered-independent-voting_republicans,
        "election_republicans": voting_republicans, "election_independents": independent}

for _state, _cities in CITY_DATA.items():
    for _city, _data in list(_cities.items()):
        _cities[_city] = modeled_city_registration(_data, CITY_PVI_REFERENCE[_city], REGISTRATION_REPUBLICAN_SHARES[_city])

CITY_POPULATIONS = {
 state: {
     city: data["population"]
     for city, data in cities.items()
 }
 for state, cities in CITY_DATA.items()
}
CITY_TO_STATE = {}
for state, cities in CITY_DATA.items():
 for city in cities:
     CITY_TO_STATE[city] = state
# ============================================================
# RELIGION / HOMETOWN MIGRATION
# ============================================================
def normalize_religion_fields(history_data):
    """Persist Chapter 1 city religion data and permanent person religion/geography."""
    history_data["religious_makeup"] = RELIGIOUS_MAKEUP
    history_data["religious_patterns"] = RELIGIOUS_PATTERNS
    history_data["religion_assignment"] = {
        "method": "Random weighted draw from the politician's permanent home city's Chapter 1 religious percentages.",
        "traditions": list(RELIGION_NAMES),
        "source_section": "Chapter 1, Section 1.12 Religion & Religious Attendance",
        "permanence": "Religion is assigned once per politician and never changes thereafter.",
        "lock_field": "religion_locked_value",
    }
    registry = history_data.setdefault("politicians", {})
    for person in registry.values():
        assign_city_and_religion(person)
    # National candidates/officeholders that previously said Unknown city/state
    # get one permanent random city/state, reused for that politician everywhere.
    for seat_id, races in history_data.get("election_history", {}).items():
        for race in races or []:
            office = race.get("office")
            if not office and isinstance(seat_id, str):
                office = seat_id.split(" | ", 1)[0]
            for candidate in race.get("candidates", []) or []:
                if not isinstance(candidate, dict) or not candidate.get("name"):
                    continue
                name = candidate["name"]
                person = registry.get(name)
                if person is None:
                    person = {
                        "name": name,
                        "gender": candidate.get("gender", "Unknown"),
                        "party": candidate.get("party"),
                        "quality": candidate.get("quality", candidate.get("quality_index", 50)),
                        "birth_year": candidate.get("birth_year"),
                        "age": candidate.get("age"),
                        "home_city": candidate.get("home_city") or candidate.get("city"),
                        "home_state": candidate.get("home_state") or candidate.get("state"),
                        "religion": candidate.get("religion"),
                    }
                    registry[name] = person
                assign_city_and_religion(person)
                candidate["home_city"] = person["home_city"]
                candidate["home_state"] = person["home_state"]
                candidate["city"] = person["home_city"]
                candidate["state"] = person["home_state"]
                candidate["religion"] = person["religion"]
    def walk(obj):
        if isinstance(obj, dict):
            name = obj.get("name")
            if name and name in registry:
                reg = registry[name]
                for field in ("home_city", "home_state", "religion", "religion_locked", "religion_locked_value"):
                    obj[field] = reg.get(field)
                if "city" in obj:
                    obj["city"] = reg.get("home_city")
                if "state" in obj:
                    obj["state"] = reg.get("home_state")
            for value in obj.values():
                walk(value)
        elif isinstance(obj, list):
            for value in obj:
                walk(value)
    walk(history_data)
# ============================================================
# BASELINE LABELS
# ============================================================
CITY_BASELINES = {}
for state, cities in CITY_DATA.items():
 for city, data in cities.items():
     partisan_total = (
         data["election_democrats"] +
         data["election_republicans"]
     )
     if partisan_total == 0:
         partisan_margin = 0.0
     else:
         partisan_margin = (
             (
                 data["election_democrats"] -
                 data["election_republicans"]
             )
             * 100.0
             / partisan_total
         )
     if partisan_margin >= 20:
         label = "Very Solid Blue"
     elif partisan_margin >= 15:
         label = "Solid Blue"
     elif partisan_margin >= 7.5:
         label = "Likely Blue"
     elif partisan_margin >= 2.5:
         label = "Lean Blue"
     elif partisan_margin > -2.5:
         label = "Very Close"
     elif partisan_margin > -7.5:
         label = "Lean Red"
     elif partisan_margin > -15:
         label = "Likely Red"
     elif partisan_margin > -20:
         label = "Solid Red"
     else:
         label = "Very Solid Red"
     CITY_BASELINES[city] = (
         label,
         partisan_margin
     )
# ============================================================
# NAMES
# ============================================================
MALE_NAMES = [
    "James", "John", "William", "Michael", "David", "Robert", "Thomas",
    "Daniel", "Joseph", "Charles", "Christopher", "Matthew", "Andrew",
    "Anthony", "Joshua", "Alexander", "Samuel", "Henry", "George",
    "Edward", "Jack", "Benjamin", "Jacob", "Lucas", "Mason", "Ethan",
    "Logan", "Oliver", "Noah", "Liam", "Owen", "Ryan", "Nathan",
    "Dylan", "Luke", "Adam", "Isaac", "Evan", "Caleb", "Connor",
    "Eli", "Nathaniel", "Aaron", "Cameron", "Jason", "Brandon",
    "Justin", "Austin", "Zachary", "Jonathan",
    "Richard", "Donald", "Paul", "Mark", "Steven", "Kenneth", "Kevin",
    "Brian", "Timothy", "Ronald", "Jeffrey", "Nicholas", "Frank", "Gary",
    "Eric", "Stephen", "Larry", "Raymond", "Scott", "Gregory", "Patrick",
    "Walter", "Dennis", "Jerry", "Peter", "Douglas", "Harold", "Arthur",
    "Carl", "Albert", "Lawrence", "Joe", "Christian", "Willie", "Gerald",
    "Jeremy", "Roger", "Keith", "Jesse", "Terry", "Harry", "Ralph",
    "Roy", "Louis", "Jordan", "Gabriel", "Bryan", "Bruce", "Billy",
    "Eugene", "Elijah", "Juan", "Alan", "Vincent", "Russell", "Wayne",
    "Howard", "Fred", "Philip", "Randy", "Victor", "Johnny", "Bobby",
    "Martin", "Bradley", "Phillip", "Travis", "Shawn", "Carlos", "Theodore",
    "Clarence", "Ernest", "Stanley", "Craig", "Leonard", "Cody", "Jackson",
    "Luis", "Francis", "Earl", "Jimmy", "Danny", "Alex", "Todd", "Dale",
    "Joel", "Allen", "Adrian", "Frederick", "Angel", "Antonio", "Curtis",
    "Hunter", "Julian", "Marvin", "Ian", "Norman", "Aiden", "Leo", "Tony",
    "Jayden", "Isaiah", "Glenn", "Rodney", "Edwin", "Melvin", "Alfred",
    "Jesus", "Wesley", "Steve", "Chad", "Marcus", "Derek", "Lee", "Jeffery",
    "Herbert", "Ricky", "Trevor", "Garrett", "Brent", "Cole", "Mario",
    "Ivan", "Ricardo", "Derrick", "Alejandro", "Josiah", "Francisco",
    "Franklin", "Marc", "Tom", "Jorge", "Clayton", "Maurice", "Herman",
    "Grant", "Colin", "Everett", "Nolan", "Lester", "Gilbert", "Carson",
    "Andre", "Omar", "Neil", "Darren", "Arnold", "Asher", "Riley",
    "Fernando", "Abraham", "Karl", "Roland", "Lincoln", "Nicolas", "Ezra",
    "Roman", "Johnathan", "Clinton", "Tanner", "Marshall", "Kurt", "Kaleb",
    "Ben", "Dalton", "Angelo", "Sidney", "Julius", "Hugh", "Tim", "Brad",
    "Wallace", "Lorenzo", "Jonah", "Byron", "Rick", "Ross", "Felix", "Sergio",
    "Archie", "Ira", "Neal", "Alec", "Gerardo", "Geoffrey", "Emanuel",
    "Horace", "Chance", "Wendell", "Darius", "Colby", "Joey", "Rudolph",
    "Tucker", "Brooks", "Marcos", "Forrest", "Bennie", "Amir", "Willis",
    "Edmund", "Kenny", "Grady", "Jude", "Bryant", "Emilio", "Trent", "Noel",
    "Kelvin", "Daniil", "Kaiden", "Rene", "Dante", "Nick", "Dawson", "Clark", "Rudy",
    "Pablo", "Waylon", "Griffin", "Randolph", "Salvador", "Orlando", "Ellis",
    "Malik", "Carlton", "Wilson", "Benny", "Tyson", "Garry", "Alton", "Ty",
    "Roderick", "Delbert", "Loren", "Lane", "Braden", "Will", "Maddox",
    "Rowan", "Alonzo", "Myron", "Gael", "Kingston", "Ernesto", "Zion",
    "Irving", "Walker", "Fabian", "Pete", "Sammy", "Brock", "Quentin",
    "Jayce", "Sylvester", "Ismael", "Lukas", "Irvin", "Clay", "Reid",
    "Laurence", "Nickolas", "Desmond", "Ryker", "Sherman", "Emiliano",
    "Woodrow", "Xander", "Ervin", "Otto", "Conrad", "Kameron", "Kyler",
    "Keegan", "Roosevelt", "Solomon", "Hugo", "Sheldon", "Sterling", "Gregg",
    "River", "Drake", "Terrell", "Ron", "Quinn", "Cornelius", "Dexter",
    "Chandler", "Amos", "Rufus", "Demetrius", "Jayson", "Carroll", "Reed",
    "Kendall", "Orville", "Micheal", "Dustin", "Dillon", "Dominic", "Donovan",
    "Deacon", "Dean", "Drew", "Emmett", "Finn", "Gavin", "Gideon", "Holden",
    "Hudson", "Jared", "Jasper", "Jaxon", "Jonas", "Micah", "Miles",
    "Mitchell", "Nate", "Parker", "Preston", "Reese", "Sawyer", "Silas",
    "Spencer", "Theo", "Tristan", "Warren", "Wade", "Zane", "Zayne", "Beau",
    "Blake", "Blaine", "Brockton", "Bryce", "Carter", "Chase", "Clarkson",
    "Cruz", "Easton", "Grayson", "Hayden", "Jace", "Jaden", "Jalen", "Jaylen",
    "Kaden", "Kane", "Kieran", "Knox"
]
FEMALE_NAMES = [
    "Mary", "Elizabeth", "Patricia", "Jennifer", "Linda", "Barbara",
    "Susan", "Jessica", "Sarah", "Karen", "Nancy", "Lisa", "Margaret",
    "Betty", "Sandra", "Ashley", "Kimberly", "Emily", "Donna",
    "Michelle", "Carol", "Amanda", "Melissa", "Deborah", "Stephanie",
    "Rebecca", "Laura", "Sharon", "Cynthia", "Kathleen", "Amy",
    "Angela", "Shirley", "Anna", "Brenda", "Pamela", "Emma", "Nicole",
    "Helen", "Samantha", "Katherine", "Christine", "Debra", "Rachel",
    "Carolyn", "Janet", "Catherine", "Maria", "Heather", "Diane",
    "Julie", "Joyce", "Victoria", "Kelly", "Christina", "Lauren",
    "Joan", "Evelyn", "Olivia", "Judith", "Megan", "Cheryl",
    "Martha", "Andrea", "Frances", "Hannah", "Jacqueline", "Ann",
    "Gloria", "Jean", "Kathryn", "Abigail", "Alice", "Teresa",
    "Sara", "Janice", "Doris", "Madison", "Julia", "Grace",
    "Judy", "Theresa", "Rose", "Beverly", "Denise", "Brittany",
    "Danielle", "Diana", "Natalie", "Sophia", "Isabella", "Alexis",
    "Charlotte", "Kayla", "Molly", "Mia", "Alyssa", "Bailey",
    "Hailey", "Lori", "Tiffany", "Courtney", "Crystal", "Tammy",
    "Monica", "Wendy", "Dawn", "Kristin", "Kristen", "Erin",
    "Vanessa", "Kristina", "April", "Jamie", "Shelly", "Kelsey",
    "Kaitlyn", "Brooke", "Jenna", "Leah", "Gabrielle", "Savannah",
    "Trinity", "Ariana", "Riley", "Autumn", "Peyton", "Aubrey",
    "Brooklyn", "Claire", "Lucy", "Lillian", "Lily", "Eleanor",
    "Ellie", "Natalia", "Caroline", "Mackenzie", "Kennedy", "Skylar",
    "Violet", "Aurora", "Bella", "Stella", "Penelope", "Hazel",
    "Nora", "Scarlett", "Layla", "Chloe", "Zoey", "Zoe",
    "Luna", "Maya", "Naomi", "Elena", "Elise", "Eva",
    "Valerie", "Vivian", "Cora", "Ruby", "Clara", "Ivy",
    "Sadie", "Piper", "Quinn", "Willow", "Everly", "Emilia",
    "Eliana", "Josephine", "Adeline", "Madeline", "Madelyn", "Delilah",
    "Faith", "Nevaeh", "Serenity", "Jasmine", "Jocelyn", "Brianna",
    "Sabrina", "Adriana", "Valeria", "Camila", "Gabriella", "Isabel",
    "Bianca", "Alana", "Arianna", "Alaina", "Melody", "Phoebe",
    "Lydia", "Genevieve", "Margot", "Rosemary", "Ruth", "Esther",
    "Miriam", "Holly", "Bethany", "Hope", "Joy", "June",
    "Jane", "Anne", "Elaine", "Louise", "Ellen", "Darlene",
    "Bonnie", "Connie", "Vicki", "Yvonne", "Carmen", "Rosa",
    "Sylvia", "Lucille", "Lorraine", "Bernice", "Florence", "Edith",
    "Irene", "Mildred", "Dorothy", "Pearl", "Vera", "Viola",
    "Virginia", "Maxine", "Pauline", "Marjorie", "Marianne", "Marissa",
    "Melinda", "Meredith", "Mallory", "Miranda", "Michaela", "Michele",
    "Morgan", "Mckenna", "Maddie", "Maddison", "Makayla", "Makenzie",
    "Kendall", "Kendra", "Kiara", "Kiana", "Keira", "Kira",
    "Kylie", "Kyla", "Kaylin", "Kara", "Karina", "Katrina",
    "Kristine", "Krista", "Kirsten", "Keri", "Kim", "Cassandra",
    "Chelsea", "Cheyenne", "Caitlin", "Cecilia", "Celeste", "Christie",
    "Clarissa", "Colleen", "Corinne", "Carly", "Carla", "Carissa",
    "Cara", "Candace", "Camille", "Chantal", "Chanel", "Daisy",
    "Dakota", "Delaney", "Destiny", "Dominique", "Erica", "Erika",
    "Esmeralda", "Estelle", "Felicity", "Georgia", "Giselle", "Gwendolyn",
    "Harper", "Isabelle", "Jade", "Janelle", "Jillian", "Joanna",
    "Jordan", "Josie", "Juliana", "Juliette", "Karissa", "Lana",
    "Lena", "Leslie", "Lindsey", "Lindsay", "Logan", "Mariana",
    "Marina", "Marlene", "Mikayla", "Mina", "Monique", "Myra",
    "Nadia", "Nina", "Noelle", "Paige", "Paris", "Presley",
    "Reagan", "Reese", "Rosalie", "Roselyn", "Sasha", "Selena",
    "Serena", "Shannon", "Shelby", "Sierra", "Skye", "Summer",
    "Sydney", "Tara", "Taryn", "Taylor", "Tessa", "Valentina",
    "Veronica", "Whitney", "Wynne", "Yasmin", "Zara", "Zaria",
    "Marie", "Annie", "Amber", "Ella", "Ava", "Kathy",
    "Lois", "Phyllis", "Allison", "Audrey", "Tracy", "Rita",
    "Wanda", "Paula", "Ethel", "Norma", "Gladys", "Carrie",
    "Cindy", "Sheila", "Alicia", "Sherry", "Thelma", "Suzanne",
    "Anita", "Joanne", "Dolores", "Geraldine", "Rhonda", "Bertha",
    "Juanita", "Sally", "Gail", "Beatrice", "Dana", "Eileen",
    "Marion", "Debbie", "Elsie", "Ida", "Renee", "Cathy",
    "Bessie", "Jessie", "Annette", "Laurie", "Avery", "Stacy",
    "Jeanette", "Jeanne", "Christiana", "Anastasia"
]
LAST_NAMES = [
 "Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis",
 "Wilson", "Taylor", "Anderson", "Thomas", "Moore", "Martin",
 "Jackson", "Thompson", "White", "Harris", "Clark", "Lewis",
 "Robinson", "Walker", "Young", "Allen", "King", "Wright", "Scott",
 "Green", "Baker", "Adams", "Nelson", "Hill", "Ramirez", "Campbell",
 "Mitchell", "Roberts", "Carter", "Phillips", "Evans", "Turner",
 "Torres", "Parker", "Collins", "Edwards", "Stewart", "Flores",
 "Morris", "Nguyen", "Murphy", "Rivera", "Cook", "Rogers", "Morgan",
 "Peterson", "Cooper", "Reed", "Bailey", "Bell", "Gomez", "Kelly",
 "Howard", "Ward", "Cox", "Diaz", "Richardson", "Wood", "Watson",
 "Brooks", "Bennett", "Gray", "James", "Reyes", "Cruz", "Hughes",
 "Price", "Myers", "Long", "Foster", "Sanders", "Ross", "Morales",
 "Powell", "Sullivan", "Russell", "Ortiz", "Jenkins", "Gutierrez",
 "Perry", "Butler", "Barnes", "Fisher", "Henderson", "Coleman",
 "Simmons", "Patterson", "Jordan", "Reynolds", "Hamilton", "Graham",
 "Kim", "Gonzales"
]
# ============================================================
# ENVIRONMENTS
# ============================================================

# ------------------------------------------------------------
# OREGON NAME POOLS (Hispanic share of each city follows Census figures)
# ------------------------------------------------------------
HISPANIC_MALE_NAMES = ["Jose","Juan","Luis","Carlos","Miguel","Jesus","Manuel","Ricardo","Roberto","Alejandro","Javier","Fernando","Eduardo","Mario","Raul","Rafael","Sergio","Armando","Hector","Ernesto","Gilberto","Rolando","Arturo","Oscar","Pedro","Gerardo","Enrique","Adrian","Andres","Cesar","Diego","Esteban","Francisco","Guillermo","Ignacio","Joaquin","Leonel","Lorenzo","Marcos","Nicolas","Omar","Pablo","Ramon","Rene","Salvador","Tomas","Victor","Abel","Alberto","Benito"]
HISPANIC_FEMALE_NAMES = ["Maria","Guadalupe","Rosa","Ana","Carmen","Sofia","Isabel","Elena","Lucia","Patricia","Veronica","Gloria","Alma","Yolanda","Irma","Norma","Leticia","Silvia","Teresa","Martha","Laura","Monica","Adriana","Alicia","Angela","Araceli","Beatriz","Blanca","Brenda","Cristina","Diana","Dolores","Esperanza","Gabriela","Graciela","Imelda","Juanita","Lourdes","Marisol","Mercedes","Olivia","Paola","Rebeca","Rocio","Sandra","Selena","Valeria","Ximena","Yesenia","Carolina"]
HISPANIC_LAST_NAMES = ["Garcia","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Perez","Sanchez","Ramirez","Torres","Flores","Rivera","Gomez","Diaz","Reyes","Morales","Cruz","Ortiz","Gutierrez","Chavez","Ramos","Ruiz","Mendoza","Aguilar","Castillo","Vasquez","Jimenez","Moreno","Herrera","Medina","Castro","Vargas","Guerrero","Munoz","Salinas","Soto","Delgado","Villarreal","Cantu","Garza","Trevino","Salazar","Zamora","Pena","Contreras","Silva","Montoya","Alvarado","Rangel","Cavazos"]
OREGON_HISPANIC_SHARE = {}
OREGON_STATEWIDE_HISPANIC_SHARE = 0

ENVIRONMENTS = [
 ("Blue Megatsunami", 18.0),
 ("Blue Tsunami", 14.0),
 ("Very Strong Democratic", 11.0),
 ("Strong Democratic", 8.0),
 ("Democratic", 5.0),
 ("Slight Democratic", 2.0),
 ("Neutral", 0.0),
 ("Slight Republican", -2.0),
 ("Republican", -5.0),
 ("Strong Republican", -8.0),
 ("Very Strong Republican", -11.0),
 ("Red Tsunami", -14.0),
 ("Red Megatsunami", -18.0),
]
# ============================================================
# SENATE SCHEDULE
# ============================================================
SENATE_SCHEDULE = {0: [('Clatsop', 1), ('Columbia', 2), ('Coos', 1), ('Harney', 2), ('Klamath', 1)], 1: [('Clatsop', 2), ('Willamette', 1), ('Coos', 2), ('Wallowa', 1), ('Klamath', 2)], 2: [('Willamette', 2), ('Columbia', 1), ('Wallowa', 2), ('Harney', 1)]}
# ============================================================
# HISTORY
# ============================================================
def ensure_birth_year(person, reference_year=None):
    """Give every politician one permanent birth year.
    New politicians are created with a birth year.  Older save files that
    only stored an age are migrated once using the year in which that age
    was recorded.  The birth year is never changed afterward.
    """
    if person is None:
        return None
    if person.get("birth_year") is not None:
        person["birth_year"] = int(person["birth_year"])
        return person["birth_year"]
    if reference_year is None:
        reference_year = history.get("year", STARTING_YEAR)
    age = person.get("age")
    if age is None:
        age = random.randint(35, 68)
    person["birth_year"] = int(reference_year) - int(age)
    return person["birth_year"]
def refresh_person_age(person, year=None):
    """Derive age from birth year, freezing it once the person has died."""
    if person is None:
        return None
    if year is None:
        year = history.get("year", STARTING_YEAR)
    death_year = person.get("death_year")
    death_age = person.get("death_age")
    if death_year is not None and death_age is not None and int(year) >= int(death_year):
        person["age"] = int(death_age)
        return person["age"]
    birth_year = ensure_birth_year(person, year)
    person["age"] = int(year) - int(birth_year)
    return person["age"]
def politician_is_dead(person, year=None):
    if person is None or person.get("death_year") is None:
        return False
    if year is None:
        year = history.get("year", STARTING_YEAR)
    return int(year) >= int(person["death_year"])
def politician_is_currently_in_office(name):
    for store_name in ("representatives", "governors", "senators"):
        for person in history.get(store_name, {}).values():
            if person.get("name") == name:
                return True
    for key in ("president", "vice_president"):
        person = history.get(key)
        if isinstance(person, dict) and person.get("name") == name:
            return True
    return False
def politician_career_end_year(name, history_data=None):
    """Return the last year of any known term or election for this politician."""
    if history_data is None:
        history_data = history
    years = []
    for entries in history_data.get("seat_history", {}).values():
        for entry in entries:
            if entry.get("name") == name:
                for field in ("start_year", "end_year"):
                    if isinstance(entry.get(field), int):
                        years.append(entry[field])
    for races in history_data.get("election_history", {}).values():
        for race in races:
            year = race.get("year")
            if isinstance(year, int) and any(
                c and c.get("name") == name for c in race.get("candidates", [])
            ):
                years.append(year)
    return max(years) if years else None
def mark_politician_retired(person):
    if person is None:
        return
    person["retired"] = True
    person["career_status"] = "Retired"
    person["retirement_year"] = current_year if "current_year" in globals() else history.get("year", STARTING_YEAR)
def retirement_death_probability(age):
    """Annual death chance for retired politicians older than 80."""
    age = float(age)
    if age <= RETIREMENT_DEATH_START_AGE:
        return 0.0
    if age >= RETIREMENT_DEATH_CERTAIN_AGE:
        return RETIREMENT_DEATH_MAX_PROBABILITY
    span = RETIREMENT_DEATH_CERTAIN_AGE - RETIREMENT_DEATH_START_AGE
    progress = (age - RETIREMENT_DEATH_START_AGE) / span
    return 0.01 + progress * (RETIREMENT_DEATH_MAX_PROBABILITY - 0.01)
def choose_legacy_death_age(person, current_year, history_data=None):
    """Choose an 80-110 death age after the known political career."""
    birth_year = int(ensure_birth_year(person, current_year))
    career_end = politician_career_end_year(person.get("name"), history_data)
    minimum_age = RETIREMENT_DEATH_START_AGE
    if career_end is not None:
        minimum_age = max(minimum_age, career_end - birth_year + 1)
    if minimum_age > RETIREMENT_DEATH_CERTAIN_AGE:
        return RETIREMENT_DEATH_CERTAIN_AGE
    return random.randint(minimum_age, RETIREMENT_DEATH_CERTAIN_AGE)
def migrate_legacy_death_records(history_data):
    """Add permanent death fields and repair politicians already older than 110."""
    simulation_year = int(history_data.get("year", STARTING_YEAR))
    for person in history_data.get("politicians", {}).values():
        ensure_birth_year(person, simulation_year)
        if person.get("death_year") is not None and person.get("death_age") is None:
            person["death_age"] = int(person["death_year"]) - int(person["birth_year"])
        if (
            person.get("retired")
            or str(person.get("career_status", "")).lower() == "retired"
            or str(person.get("career", "")).lower() == "retired"
        ):
            person["retired"] = True
            if person.get("career_status") != "Deceased":
                person["career_status"] = "Retired"
        current_age = simulation_year - int(person["birth_year"])
        if person.get("death_year") is None and current_age > RETIREMENT_DEATH_CERTAIN_AGE:
            death_age = choose_legacy_death_age(person, simulation_year, history_data)
            person["death_age"] = int(death_age)
            person["death_year"] = int(person["birth_year"]) + int(death_age)
            person["retired"] = True
            person["career_status"] = (
                "Deceased" if person["death_year"] <= simulation_year else "Retired"
            )
        if person.get("death_year") is not None:
            person["death_year"] = int(person["death_year"])
            person["death_age"] = int(person["death_age"])
            if person["death_year"] <= simulation_year:
                person["retired"] = True
                person["career_status"] = "Deceased"
                person["age"] = person["death_age"]
def process_retired_politician_deaths(until_year):
    """Check retired politicians once for every calendar year through until_year."""
    start_year = int(history.get("last_death_check_year", until_year - 1)) + 1
    if start_year > int(until_year):
        return
    for check_year in range(start_year, int(until_year) + 1):
        for name, person in list(history.get("politicians", {}).items()):
            if politician_is_dead(person, check_year):
                continue
            if not person.get("retired") or politician_is_currently_in_office(name):
                continue
            age = check_year - int(ensure_birth_year(person, check_year))
            if age <= RETIREMENT_DEATH_START_AGE:
                continue
            if random.random() < retirement_death_probability(age):
                person["death_year"] = check_year
                person["death_age"] = age
                person["age"] = age
                person["career_status"] = "Deceased"
    history["last_death_check_year"] = int(until_year)
def default_history():
 return {
     "year": STARTING_YEAR,
     "representatives": {},
     "governors": {},
     "senators": {},
     "president": None,
       "vice_president": None,
     # Permanent records for politicians.
     "politicians": {},
     # Complete officeholder history organized by individual seat.
     "seat_history": {},
     # Complete election history organized by individual seat.
     "election_history": {},
     # Flat master records rebuilt before every JSON save.
     "all_elections": [],
     "all_candidates": {},
     "all_officeholders": [],
     # Special elections created when Senators resign early.
     "special_senate_elections": {},
     "past_elections": [],
     "last_death_check_year": STARTING_YEAR - 1
 }
def load_history():
 try:
     with open(HISTORY_FILE, "r") as f:
         history = json.load(f)
 except Exception:
     history = default_history()
 defaults = default_history()
 for key, value in defaults.items():
     if key not in history:
         history[key] = value
 # Migrate all existing politicians to permanent birth years.
 # Historical election records provide the most precise year/age pairing.
 for seat_id, races in history.get("election_history", {}).items():
     for race in races:
         race_year = race.get("year", history.get("year", STARTING_YEAR))
         for candidate in race.get("candidates", []):
             if not candidate or not candidate.get("name"):
                 continue
             if candidate.get("birth_year") is None and candidate.get("age") is not None:
                 candidate["birth_year"] = int(race_year) - int(candidate["age"])
             if candidate.get("birth_year") is not None:
                 candidate["age"] = int(race_year) - int(candidate["birth_year"])
             name = candidate["name"]
             registry = history["politicians"].get(name)
             if registry is None:
                 history["politicians"][name] = {
                     "name": name,
                     "gender": candidate.get("gender", "Unknown"),
                     "party": candidate.get("party"),
                     "quality": candidate.get("quality", candidate.get("quality_index", 50)),
                     "birth_year": candidate.get("birth_year"),
                     "age": candidate.get("age"),
                     "home_state": candidate.get("home_state") or candidate.get("state"),
                     "home_city": candidate.get("home_city") or candidate.get("city")
                 }
             elif registry.get("birth_year") is None and candidate.get("birth_year") is not None:
                 registry["birth_year"] = candidate["birth_year"]
 # Re-write historical candidate ages from the same permanent birth year.
 for seat_id, races in history.get("election_history", {}).items():
     for race in races:
         race_year = race.get("year", history.get("year", STARTING_YEAR))
         for candidate in race.get("candidates", []):
             if not candidate or not candidate.get("name"):
                 continue
             registry = history.get("politicians", {}).get(candidate["name"])
             if registry:
                 ensure_birth_year(registry, history.get("year", STARTING_YEAR))
                 candidate["birth_year"] = registry.get("birth_year")
                 candidate["age"] = int(race_year) - int(candidate["birth_year"])
 for person in history.get("politicians", {}).values():
     ensure_birth_year(person, history.get("year", STARTING_YEAR))
     refresh_person_age(person, history.get("year", STARTING_YEAR))
 for store_name in ("representatives", "governors", "senators"):
     for person in history.get(store_name, {}).values():
         ensure_birth_year(person, history.get("year", STARTING_YEAR))
         refresh_person_age(person, history.get("year", STARTING_YEAR))
 if history.get("president"):
     ensure_birth_year(history["president"], history.get("year", STARTING_YEAR))
     refresh_person_age(history["president"], history.get("year", STARTING_YEAR))
 if history.get("vice_president"):
     ensure_birth_year(history["vice_president"], history.get("year", STARTING_YEAR))
     refresh_person_age(history["vice_president"], history.get("year", STARTING_YEAR))
 # Backward compatibility for older save files.
 history.setdefault("seat_history", {})
 history.setdefault("election_history", {})
 # Migrate mortality data before reconstructing active office history.
 migrate_legacy_death_records(history)
 normalize_religion_fields(history)
 for office_label, store_name in (("Representative", "representatives"), ("Governor", "governors"), ("Senator", "senators")):
     for key, person in history.get(store_name, {}).items():
         seat_id = office_label + " | " + str(key)
         entries = history["seat_history"].setdefault(seat_id, [])
         if not any(e.get("name") == person.get("name") and e.get("end_year") is None for e in entries):
             entries.append({"name": person.get("name"), "party": person.get("party"), "birth_year": person.get("birth_year"), "age": person.get("age"), "home_city": person.get("home_city"), "home_state": person.get("home_state"), "quality": person.get("quality"), "start_year": person.get("first_elected", history.get("year", STARTING_YEAR)), "end_year": None})
 if history.get("president"):
     person = history["president"]
     entries = history["seat_history"].setdefault("President | Republic of Oregon", [])
     if not any(e.get("name") == person.get("name") and e.get("end_year") is None for e in entries):
         entries.append({"name": person.get("name"), "party": person.get("party"), "birth_year": person.get("birth_year"), "age": person.get("age"), "home_city": person.get("home_city"), "home_state": person.get("home_state"), "quality": person.get("quality"), "start_year": person.get("first_elected", history.get("year", STARTING_YEAR)), "end_year": None})
 if history.get("vice_president"):
     person = history["vice_president"]
     entries = history["seat_history"].setdefault("Vice President | Republic of Oregon", [])
     if not any(e.get("name") == person.get("name") and e.get("end_year") is None for e in entries):
         entries.append({"name": person.get("name"), "party": person.get("party"), "birth_year": person.get("birth_year"), "age": person.get("age"), "home_city": person.get("home_city"), "home_state": person.get("home_state"), "quality": person.get("quality"), "start_year": person.get("first_elected", history.get("year", STARTING_YEAR)), "end_year": None})
 # Normalize every historical officeholder entry to the politician's one
 # permanent birth year.  Ages remain derived values for compatibility.
 for entries in history.get("seat_history", {}).values():
     for entry in entries:
         if not entry or not entry.get("name"):
             continue
         registry = history.get("politicians", {}).get(entry["name"])
         if registry:
             ensure_birth_year(registry, history.get("year", STARTING_YEAR))
             entry["birth_year"] = registry.get("birth_year")
             start_year = entry.get("start_year", history.get("year", STARTING_YEAR))
             entry["age"] = int(start_year) - int(entry["birth_year"])
 # Repair existing officeholders that were created before statewide
 # outsiders were assigned a hometown city.
 for store_name in ("governors", "senators", "representatives"):
     for person in history.get(store_name, {}).values():
         state = person.get("home_state")
         if state and not person.get("home_city"):
             if store_name == "representatives":
                 # Representative key data normally already fixes this later,
                 # but keep a valid state-city fallback here too.
                 state_cities = list(CITY_DATA.get(state, {}).keys())
                 person["home_city"] = (
                     random.choice(state_cities)
                     if state_cities
                     else "Unknown city"
                 )
             else:
                 state_cities = list(CITY_DATA.get(state, {}).keys())
                 person["home_city"] = (
                     random.choice(state_cities)
                     if state_cities
                     else "Unknown city"
                 )
 # Repair older election-history records created before candidate
 # geography/quality fields were standardized.
 for seat_id, races in history.get("election_history", {}).items():
     for race in races:
         normalized_candidates = []
         for candidate in race.get("candidates", []):
             if not candidate:
                 continue
             city = candidate.get("city") or candidate.get("home_city")
             state = candidate.get("state") or candidate.get("home_state")
             # Representative seats provide a useful fallback for old records.
             if not city and seat_id.startswith("Representative | "):
                 city = seat_id.split(" | ", 1)[1]
             if not state and city:
                 state = CITY_TO_STATE.get(city)
             candidate["city"] = city or "Unknown city"
             candidate["state"] = state or "Unknown state"
             candidate["home_city"] = candidate["city"]
             candidate["home_state"] = candidate["state"]
             quality = candidate.get(
                 "quality_index",
                 candidate.get("quality", 50)
             )
             candidate["quality_index"] = quality
             candidate["quality"] = quality
             candidate["percent"] = round(
                 float(candidate.get("percent", 0)),
                 1
             )
             normalized_candidates.append(candidate)
         race["candidates"] = normalized_candidates
         # Remember EVERY candidate from every previously saved election.
         # Older versions already stored candidates inside election_history,
         # but they were not necessarily restored to the permanent politician
         # registry when the program was restarted.  This makes losing
         # candidates just as permanent as winners and prevents their names
         # from being generated again in future elections.
         for candidate in normalized_candidates:
             if not candidate or not candidate.get("name"):
                 continue
             name = candidate["name"]
             if name not in history["politicians"]:
                 history["politicians"][name] = {
                     "name": name,
                     "gender": candidate.get("gender", "Unknown"),
                     "party": candidate.get("party"),
                     "quality": candidate.get(
                         "quality",
                         candidate.get("quality_index", 50)
                     ),
                     "age": candidate.get("age"),
                     "home_state": candidate.get("home_state") or candidate.get("state"),
                     "home_city": candidate.get("home_city") or candidate.get("city")
                 }
 # Ensure deceased politicians are shown as out of office in seat history
 # at their recorded death year, not merely at the year the file is loaded.
 for entries in history.get("seat_history", {}).values():
     for entry in entries:
         name = entry.get("name")
         registry = history.get("politicians", {}).get(name, {})
         if registry.get("death_year") is not None and entry.get("end_year") is None:
             entry["end_year"] = int(registry["death_year"])
 ensure_ideology_data(history)
 return history
def rebuild_master_history(history):
 """Rebuild flat permanent indexes from the detailed histories."""
 all_officeholders = []
 for seat_id, entries in history.get("seat_history", {}).items():
     if " | " in seat_id:
         office, seat = seat_id.split(" | ", 1)
     else:
         office, seat = seat_id, seat_id
     for entry in entries:
         if not entry or not entry.get("name"):
             continue
         all_officeholders.append({
             "office": office,
             "seat": seat,
             "seat_id": seat_id,
             "name": entry.get("name"),
             "party": entry.get("party"),
             "birth_year": entry.get("birth_year"),
             "age_at_start": entry.get("age"),
             "home_city": entry.get("home_city"),
             "home_state": entry.get("home_state"),
             "quality": entry.get("quality"),
             "start_year": entry.get("start_year"),
             "end_year": entry.get("end_year")
         })
 all_officeholders.sort(key=lambda x: (
     x.get("start_year") if isinstance(x.get("start_year"), int) else 999999,
     x.get("office", ""), x.get("seat", ""), x.get("name", "")
 ))
 history["all_officeholders"] = all_officeholders
 all_elections = []
 all_candidates = {}
 for seat_id, races in history.get("election_history", {}).items():
     if " | " in seat_id:
         office, seat = seat_id.split(" | ", 1)
     else:
         office, seat = seat_id, seat_id
     for race in races:
         if not race:
             continue
         year = race.get("year")
         winner = race.get("winner")
         candidates = []
         for candidate in race.get("candidates", []):
             if not candidate or not candidate.get("name"):
                 continue
             c = dict(candidate)
             registry = history.get("politicians", {}).get(c.get("name"), {})
             if registry.get("birth_year") is not None:
                 c["birth_year"] = registry.get("birth_year")
                 if year is not None:
                     c["age"] = int(year) - int(c["birth_year"])
             c["is_winner"] = c.get("name") == winner
             c["election_year"] = year
             c["office"] = office
             c["seat"] = seat
             c["seat_id"] = seat_id
             candidates.append(c)
             name = c["name"]
             if name not in all_candidates:
                 all_candidates[name] = {
                     "name": name,
                     "gender": c.get("gender", "Unknown"),
                     "party": c.get("party"),
                     "quality": c.get("quality", c.get("quality_index", 50)),
                     "birth_year": c.get("birth_year"),
                     "age": c.get("age"),
                     "home_city": c.get("home_city") or c.get("city"),
                     "home_state": c.get("home_state") or c.get("state"),
                     "death_year": registry.get("death_year"),
                     "death_age": registry.get("death_age"),
                     "career_status": registry.get("career_status", "Active"),
                     "elections": []
                 }
             person = all_candidates[name]
             for field in ("gender", "party", "quality", "birth_year", "age", "home_city", "home_state", "religion"):
                 value = c.get(field)
                 if person.get(field) in (None, "Unknown") and value is not None:
                     person[field] = value
             registry = history.get("politicians", {}).get(name, {})
             person["death_year"] = registry.get("death_year")
             person["death_age"] = registry.get("death_age")
             person["career_status"] = registry.get("career_status", person.get("career_status", "Active"))
             person["elections"].append({
                 "year": year,
                 "office": office,
                 "seat": seat,
                 "seat_id": seat_id,
                 "party": c.get("party"),
                 "percent": c.get("percent", 0),
                 "result": "Winner" if c.get("name") == winner else "Loser"
             })
         all_elections.append({
             "election_id": f"{office} | {seat} | {year}",
             "year": year,
             "office": office,
             "seat": seat,
             "seat_id": seat_id,
             "election_type": race.get("election_type", "Regular"),
             "incumbent_status": race.get("incumbent_status"),
             "winner": winner,
             "winner_party": race.get("winner_party"),
             "margin": race.get("margin", 0),
             "candidates": candidates
         })
 # Keep politicians that have been remembered but have not yet appeared in
 # a saved election, such as newly generated candidates before a save.
 for name, person in history.get("politicians", {}).items():
     if name not in all_candidates:
         all_candidates[name] = {
             "name": person.get("name", name),
             "gender": person.get("gender", "Unknown"),
             "party": person.get("party"),
             "quality": person.get("quality"),
             "birth_year": person.get("birth_year"),
             "age": person.get("age"),
             "home_city": person.get("home_city"),
             "home_state": person.get("home_state"),
             "death_year": person.get("death_year"),
             "death_age": person.get("death_age"),
             "career_status": person.get("career_status", "Active"),
             "elections": []
         }
     else:
         registry = all_candidates[name]
         for field in ("gender", "party", "quality", "birth_year", "age", "home_city", "home_state", "religion"):
             if registry.get(field) in (None, "Unknown") and person.get(field) is not None:
                 registry[field] = person.get(field)
 all_elections.sort(key=lambda x: (
     x.get("year") if isinstance(x.get("year"), int) else 999999,
     x.get("office", ""), x.get("seat", "")
 ))
 history["all_elections"] = all_elections
 history["all_candidates"] = all_candidates
def get_current_simulation_year(history):
    """Return the single global year used for every living politician's age."""
    return int(history.get("year", STARTING_YEAR))
def refresh_living_ages_for_current_year(history, target_year=None):
    """Set EVERY living politician's ``age`` to the global simulation year.
    The value in ``history["year"]`` is the sole authority. Individual
    election cycles, offices, term lengths, and ``next_election`` fields are
    NEVER used for saved living ages.
    If the JSON says year 2226, every occurrence of a living politician's
    ``age`` field is ``2226 - birth_year``. If it later says 2228, every such
    occurrence becomes ``2228 - birth_year``. This applies to representatives,
    senators, governors, the president, the vice president, non-officeholders,
    and historical/derived politician records wherever that politician is
    represented in the JSON.
    Deceased politicians are excluded by their canonical registry status and
    their existing age/death-age values are left untouched.
    """
    if target_year is None:
        target_year = get_current_simulation_year(history)
    else:
        target_year = int(target_year)
    politicians = history.get("politicians", {})
    if not isinstance(politicians, dict):
        politicians = {}
    # Build the authoritative living/deceased map from the canonical registry.
    # Names are the simulation's stable politician identifiers.
    living_birth_years = {}
    deceased_names = set()
    for name, person in politicians.items():
        if not isinstance(person, dict):
            continue
        if person.get("death_year") is not None:
            deceased_names.add(name)
            continue
        birth_year = person.get("birth_year")
        if birth_year is not None:
            living_birth_years[name] = int(birth_year)
    # Update EVERY age field belonging to a living politician anywhere in the
    # JSON. This deliberately includes historical seat/election records and
    # derived registries because the requested rule is that a living person's
    # displayed age is always their age as of the current simulation year.
    # We do not touch age_at_start or other differently named historical fields.
    def update_nested(value):
        if isinstance(value, dict):
            name = value.get("name")
            if name in living_birth_years and "age" in value:
                value["age"] = target_year - living_birth_years[name]
            for child in value.values():
                update_nested(child)
        elif isinstance(value, list):
            for child in value:
                update_nested(child)
    update_nested(history)
    # A few records may not have a name field but are the dedicated current
    # officeholder objects. Synchronize them from their canonical names when
    # possible, without ever changing a deceased officeholder.
    for store_name in ("representatives", "governors", "senators"):
        store = history.get(store_name, {})
        if not isinstance(store, dict):
            continue
        for person in store.values():
            if not isinstance(person, dict):
                continue
            name = person.get("name")
            if name in living_birth_years and person.get("death_year") is None:
                person["age"] = target_year - living_birth_years[name]
    for key in ("president", "vice_president"):
        person = history.get(key)
        if not isinstance(person, dict):
            continue
        name = person.get("name")
        if name in living_birth_years and person.get("death_year") is None:
            person["age"] = target_year - living_birth_years[name]
    return target_year
def save_history(history, age_reference_year=None):
    # The JSON's own ``year`` is the ONLY authoritative global age reference.
    # This final age pass happens AFTER all derived/history rebuilding so no
    # later operation can put an old election-specific age back into the file.
    rebuild_master_history(history)
    normalize_religion_fields(history)
    ensure_ideology_data(history)
    target_year = int(history.get("year", STARTING_YEAR))
    refresh_living_ages_for_current_year(history, target_year=target_year)
    history_directory = os.path.dirname(os.path.abspath(HISTORY_FILE)) or "."
    os.makedirs(history_directory, exist_ok=True)
    temp_path = None
    try:
        fd, temp_path = tempfile.mkstemp(
            prefix=".election_history_",
            suffix=".tmp",
            dir=history_directory,
            text=True,
        )
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4)
        os.replace(temp_path, HISTORY_FILE)
        temp_path = None
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
def reserve_candidate(person):
 CANDIDATES_USED_THIS_YEAR.add(
     person["name"]
 )
def candidate_already_used(person):
 return (
     person["name"]
     in
     CANDIDATES_USED_THIS_YEAR
 )
# ============================================================
# POLITICIAN REGISTRY
# ============================================================
def register_politician(person):
 assign_city_and_religion(person)
 apply_ideology(person)
 name = person["name"]
 if name not in history["politicians"]:
     history["politicians"][name] = {
         "name": person["name"],
         "gender": person["gender"],
         "party": person["party"],
         "quality": person["quality"],
         "birth_year": ensure_birth_year(person),
         "age": refresh_person_age(person, current_year),
         # Permanent geographic identity.
         "home_state": person.get("home_state"),
         "home_city": person.get("home_city"),
         "religion": person.get("religion"),
         "religion_locked": True,
         "religion_locked_value": person.get("religion"),
         "retired": bool(person.get("retired", False)),
         "career_status": person.get("career_status", "Active"),
         "death_year": person.get("death_year"),
         "death_age": person.get("death_age")
     }
     if isinstance(person.get("ideology"), dict):
         history["politicians"][name]["ideology"] = person["ideology"]
 else:
     registry = history["politicians"][name]
     ensure_birth_year(registry, current_year)
     refresh_person_age(registry, current_year)
     if registry.get("home_state") is None:
         registry["home_state"] = (
             person.get("home_state")
         )
     if registry.get("home_city") is None:
         registry["home_city"] = (
             person.get("home_city")
         )
     if person.get("retired"):
         registry["retired"] = True
         registry["career_status"] = person.get("career_status", "Retired")
     if person.get("death_year") is not None:
         registry["death_year"] = person.get("death_year")
     if person.get("death_age") is not None:
         registry["death_age"] = person.get("death_age")
     # Religion is permanent.  Never overwrite the registry's locked value.
     assign_city_and_religion(registry)
# ============================================================
# COMPLETE OFFICEHOLDER AND ELECTION HISTORY
# ============================================================
def office_seat_id(office, key):
 if office == "President":
     return "President | Republic of Oregon"
 return office + " | " + str(key)
def make_officeholder_entry(person, start_year, end_year=None):
 return {
     "name": person.get("name"),
     "party": person.get("party"),
     "birth_year": ensure_birth_year(person),
     "age": refresh_person_age(person, current_year),
     "home_city": person.get("home_city"),
     "home_state": person.get("home_state"),
     "religion": person.get("religion"),
     "quality": person.get("quality"),
     "start_year": start_year,
     "end_year": end_year
 }
def record_seat_holder(person, office, key):
 seat_id = office_seat_id(office, key)
 entries = history.setdefault("seat_history", {}).setdefault(seat_id, [])
 # Re-election extends uninterrupted service instead of making a duplicate.
 if entries and entries[-1].get("name") == person["name"] and entries[-1].get("end_year") is None:
     return
 # A new holder closes any accidentally open prior record.
 for entry in entries:
     if entry.get("end_year") is None:
         entry["end_year"] = current_year
 entries.append(make_officeholder_entry(person, current_year, None))
def close_seat_holder(office, key, name=None):
 seat_id = office_seat_id(office, key)
 entries = history.setdefault("seat_history", {}).setdefault(seat_id, [])
 for entry in reversed(entries):
     if entry.get("end_year") is None and (name is None or entry.get("name") == name):
         entry["end_year"] = current_year
         return
def candidate_snapshot(person, percent):
 """Create one standardized, permanent election-history candidate record."""
 if person is None:
     return None
 city = person.get("home_city") or person.get("city") or "Unknown city"
 state = (
     person.get("home_state")
     or person.get("state")
     or "Unknown state"
 )
 quality = person.get(
     "quality_index",
     person.get("quality", 50)
 )
 return {
     "name": person.get("name"),
     "gender": person.get("gender"),
     "party": person.get("party"),
     "city": city,
     "state": state,
     # Keep these aliases too so older code remains compatible.
     "home_city": city,
     "home_state": state,
     "birth_year": ensure_birth_year(person),
     "age": refresh_person_age(person, current_year),
     "quality_index": quality,
     "quality": quality,
     "percent": round(float(percent), 1),
     "death_year": person.get("death_year"),
     "death_age": person.get("death_age")
 }
def record_election(office, key, result):
 """Permanently save one complete election under its individual seat."""
 seat_id = office_seat_id(office, key)
 races = history.setdefault("election_history", {}).setdefault(seat_id, [])
 democrat_snapshot = candidate_snapshot(
     result.get("democrat"),
     result.get("democratic_percent", 0)
 )
 republican_snapshot = candidate_snapshot(
     result.get("republican"),
     result.get("republican_percent", 0)
 )
 # Permanently remember BOTH candidates immediately when the election is
 # recorded.  This is important even if the candidate loses: losing a race
 # does not remove the person from the politician registry.
 for candidate in (result.get("democrat"), result.get("republican")):
     if candidate is not None:
         register_politician(candidate)
 record = {
     "year": current_year,
     "office": office,
     "seat": str(key),
     "incumbent_status": result.get("incumbent_status"),
     "election_type": result.get("election_type", "Regular"),
     "winner": result.get("winner", {}).get("name") if result.get("winner") else None,
     "winner_party": result.get("winner_party"),
     "margin": round(result.get("margin", 0), 1),
     "vice_president": (
         {
             "name": result.get("vice_president", {}).get("name"),
             "party": result.get("vice_president", {}).get("party"),
             "birth_year": result.get("vice_president", {}).get("birth_year"),
             "age": result.get("vice_president", {}).get("age")
         }
         if result.get("vice_president") else None
     ),
     "candidates": [
         democrat_snapshot,
         republican_snapshot
     ]
 }
 # If the same saved year is re-run, replace that year's record instead of
 # creating duplicate election-history entries.
 for index, old_record in enumerate(races):
     if old_record.get("year") == current_year:
         races[index] = record
         return
 races.append(record)
 races.sort(key=lambda race: race.get("year", 0))
def print_complete_history():
 print("\n" + "=" * 60)
 print("COMPLETE OFFICEHOLDER HISTORY BY SEAT")
 print("=" * 60)
 office_order = ["Representative", "Senator", "Governor", "President", "Vice President"]
 for office in office_order:
     print("\n" + office.upper() + " HISTORY")
     keys = [k for k in history.get("seat_history", {}) if k.startswith(office + " | ")]
     for seat_id in sorted(keys):
         print("\n" + seat_id)
         for h in history["seat_history"][seat_id]:
             end = h.get("end_year") if h.get("end_year") is not None else "present"
             print("  | {name} | {party} | birth year {birth_year} | age {age} | {city}, {state} | quality {quality} | {start}-{end}".format(
                 name=h.get("name"), party=h.get("party"), birth_year=h.get("birth_year"), age=h.get("age"),
                 city=h.get("home_city") or "Unknown city", state=h.get("home_state") or "Unknown state",
                 quality=h.get("quality"), start=h.get("start_year"), end=end))
 print("\n" + "=" * 60)
 print("COMPLETE ELECTION HISTORY BY SEAT")
 print("=" * 60)
 for office in office_order:
     print("\n" + office.upper() + " ELECTIONS")
     keys = [k for k in history.get("election_history", {}) if k.startswith(office + " | ")]
     for seat_id in sorted(keys):
         print("\n" + seat_id)
         for race in history["election_history"][seat_id]:
             print("  {year} | winner: {winner} ({party}) | margin {margin}%".format(
                 year=race.get("year"), winner=race.get("winner"), party=race.get("winner_party"), margin=race.get("margin")))
             for c in race.get("candidates", []):
                 if c:
                     city = c.get("city") or c.get("home_city") or "Unknown city"
                     state = c.get("state") or c.get("home_state") or "Unknown state"
                     quality = c.get("quality_index", c.get("quality", "Unknown"))
                     percent = c.get("percent", 0)
                     print(
                         f"    {c.get('name', 'Unknown')} | "
                         f"{c.get('party', 'Unknown')} | "
                         f"{city}, {state} | "
                         f"birth year {c.get('birth_year', 'Unknown')} | "
                         f"age {c.get('age', 'Unknown')} | "
                         f"{float(percent):.1f}% | "
                         f"quality index {quality}"
                     )
# ============================================================
# PEOPLE
# ============================================================
def generate_unique_name(home_city=None):
    for _ in range(10000):
        gender = random.choice(["Male", "Female"])
        first = random.choice(MALE_NAMES if gender == "Male" else FEMALE_NAMES)
        name = first + " " + random.choice(LAST_NAMES)
        if name not in history["politicians"]:
            return name, gender
    return "Politician " + str(random.randint(100000,999999)), gender
def random_city_in_state(state):
 """Return a random valid city belonging to a state."""
 cities = list(CITY_DATA.get(state, {}).keys())
 return random.choice(cities) if cities else None
def generate_candidate(
 party,
 office="Outsider",
 home_state=None,
 home_city=None
):
 # Every outsider with a state must have a real hometown in that state.
 # Representatives keep their seat city; statewide offices receive a
 # random city from the state.
 if home_state is not None and home_city is None:
     home_city = random_city_in_state(home_state)
 name, gender = generate_unique_name(home_city)
 person = {
     "name": name,
     "gender": gender,
     "party": party,
     "quality": random.randint(35, 95),
     "birth_year": random.randint(current_year - 68, current_year - 35),
     "career": office,
     "home_state": home_state,
     "home_city": home_city
 }
 refresh_person_age(person, current_year)
 register_politician(
     person
 )
 return person
def copy_person(person):
 return {
     "name": person["name"],
     "gender": person["gender"],
     "party": person["party"],
     "quality": person["quality"],
     "birth_year": ensure_birth_year(person),
     "age": refresh_person_age(person, current_year),
     "career": person.get(
         "career",
         "Politician"
     ),
     "home_state": person.get(
         "home_state"
     ),
     "home_city": person.get(
         "home_city"
     ),
     "religion": person.get("religion"),
     "retired": person.get("retired", False),
     "career_status": person.get("career_status", "Active"),
     "death_year": person.get("death_year"),
     "death_age": person.get("death_age")
 }
# ============================================================
# OFFICEHOLDER LOOKUP
# ============================================================
def all_officeholders():
 people = []
 for office in (
     "representatives",
     "governors",
     "senators"
 ):
     store = history.get(
         office,
         {}
     )
     for key, person in store.items():
         people.append(
             (
                 office,
                 key,
                 person
             )
         )
 if history.get("president"):
     people.append(
         (
             "president",
             "Republic of Oregon",
             history["president"]
         )
     )
 if history.get("vice_president"):
     people.append(("vice_president", "Republic of Oregon", history["vice_president"]))
 return people
def find_current_office(name):
 for office, key, person in all_officeholders():
     if person["name"] == name:
         return office, key, person
 return None, None, None
def remove_person_from_all_offices(name):
 for office in (
     "representatives",
     "governors",
     "senators"
 ):
     store = history[office]
     for key in list(store.keys()):
         if store[key]["name"] == name:
             office_label = {
                 "representatives": "Representative",
                 "governors": "Governor",
                 "senators": "Senator"
             }[office]
             close_seat_holder(office_label, key, name)
             del store[key]
 if (
     history.get("president")
     and
     history["president"]["name"] == name
 ):
     close_seat_holder("President", "Republic of Oregon", name)
     history["president"] = None
 if (
     history.get("vice_president")
     and
     history["vice_president"]["name"] == name
 ):
     close_seat_holder("Vice President", "Republic of Oregon", name)
     history["vice_president"] = None
# ============================================================
# SENATE SPECIAL ELECTIONS
# ============================================================
def senate_key(state, seat):
 return (
     state +
     " | Seat " +
     str(seat)
 )
def schedule_special_senate_election(
 state,
 seat,
 original_next_election
):
 key = senate_key(
     state,
     seat
 )
 history[
     "special_senate_elections"
 ][key] = {
     "state": state,
     "seat": seat,
     "term_end": original_next_election
 }
def senator_resigns_for_new_office(person):
 office, key, record = find_current_office(
     person["name"]
 )
 if office != "senators":
     return
 # Parse state and seat.
 state, seat_text = key.split(
     " | Seat "
 )
 seat = int(
     seat_text
 )
 original_next_election = record[
     "next_election"
 ]
 # Remove Senator.
 close_seat_holder("Senator", key, person["name"])
 del history["senators"][key]
 # If the seat is not otherwise scheduled this year,
 # create a special election.
 if original_next_election != current_year:
     schedule_special_senate_election(
         state,
         seat,
         original_next_election
     )
# ============================================================
# RETIREMENT
# ============================================================
def retirement_probability(age):
 if age < 55:
     return 1
 if age < 60:
     return 2
 if age < 65:
     return 5
 if age < 70:
     return 10
 if age < 75:
     return 20
 if age < 80:
     return 35
 if age < 85:
     return 55
 return 75
def incumbent_retires(person):
 return (
     random.uniform(0, 100)
     <
     retirement_probability(
         person["age"]
     )
 )
# ============================================================
# INCUMBENCY / APPROVAL
# ============================================================
def incumbent_advantage(
 terms,
 office
):
 base = {
     "Representative": 1.0,
     "Governor": 1.8,
     "Senator": 1.8,
     "President": 2.5
 }[office]
 cap = {
     "Representative": 7.0,
     "Governor": 9.0,
     "Senator": 10.0,
     "President": 12.0
 }[office]
 return min(
     cap,
     base +
     max(
         0,
         terms - 1
     ) * 1.05
 )
def approval_rating(
 person,
 environment
):
 direction = (
     1
     if person["party"] == "Democrat"
     else -1
 )
 quality_bonus = (
     person["quality"] - 50
 ) * 0.10
 environment_bonus = (
     environment *
     direction *
     1.55
 )
 longevity = min(
     4.0,
     person.get(
         "terms",
         1
     ) * 0.45
 )
 return max(
     15.0,
     min(
         85.0,
         50.0 +
         quality_bonus +
         environment_bonus +
         longevity +
         random.uniform(-5.5, 5.5)
     )
 )
# ============================================================
# VOTER REGISTRATION
# ============================================================
def get_city_population(city):
 for state, cities in CITY_DATA.items():
     if city in cities:
         return cities[city][
             "population"
         ]
 return 0
def create_registered_voters(city):
 state = CITY_TO_STATE.get(
     city
 )
 if state is None:
     return {
         "population": 0,
         "registered_democrats": 0,
         "registered_republicans": 0,
         "independents": 0
     }
 data = CITY_DATA[state][city]
 return {
     "population": data[
         "population"
     ],
     "registered_democrats": data[
         "election_democrats"
     ],
     "registered_republicans": data[
         "election_republicans"
     ],
     "independents": data[
         "election_independents"
     ]
 }
# ============================================================
# TERM LIMITS
# ============================================================
def term_limit_reached(
 person,
 office
):
 if person is None:
     return False
 if office == "Governor":
     return (
         person.get(
             "terms",
             0
         )
         >= 2
     )
 if office == "President":
     return (
         person.get(
             "terms",
             0
         )
         >= 2
     )
 return False
# ============================================================
# GEOGRAPHIC ELIGIBILITY
# ============================================================
def person_can_run_in_state(
 person,
 state
):
 home_state = person.get(
     "home_state"
 )
 return (
     home_state is None
     or
     home_state == state
 )
def person_can_run_for_representative(
 person,
 city
):
 state = CITY_TO_STATE[
     city
 ]
 if not person_can_run_in_state(
     person,
     state
 ):
     return False
 home_city = person.get(
     "home_city"
 )
 return (
     home_city is None
     or
     home_city == city
 )
def person_can_run_for_governor_or_senate(
 person,
 state
):
 return person_can_run_in_state(
     person,
     state
 )
# ============================================================
# CANDIDATE RECRUITMENT
# ============================================================
def office_display_name(
 office
):
 if office == "representatives":
     return "Representative"
 if office == "governors":
     return "Governor"
 if office == "senators":
     return "Senator"
 if office == "president":
     return "President"
 if office == "vice_president":
     return "Vice President"
 return "Politician"
def choose_candidate_from_pool(
 party,
 target_office,
 allowed_sources,
 target_state=None,
 target_city=None
):
 pool = []
 for office, key, person in all_officeholders():
     if office not in allowed_sources:
         continue
     if politician_is_dead(person, current_year):
         continue
     if person["party"] != party:
         continue
     if person.get("retired"):
         continue
     if person.get("age", 0) >= 85:
         continue
     if candidate_already_used(
         person
     ):
         continue
     # Geographic restrictions.
     if target_office == "Representative":
         if not person_can_run_for_representative(
             person,
             target_city
         ):
             continue
     elif target_office in (
         "Governor",
         "Senator"
     ):
         if not person_can_run_for_governor_or_senate(
             person,
             target_state
         ):
             continue
     pool.append(
         (
             office,
             key,
             person
         )
     )
 # Term-limited former Governors and Presidents remain available for
 # lower offices even after leaving their former seat.
 if target_office in ("Representative", "Senator", "Governor"):
     for person in history.get("politicians", {}).values():
         former_office = person.get("term_limited_office")
         if former_office not in ("Governor", "President"):
             continue
         if person.get("party") != party:
             continue
         if person.get("retired"):
             continue
         if politician_is_dead(person, current_year):
             continue
         if person.get("name") in CANDIDATES_USED_THIS_YEAR:
             continue
         if person.get("name") in {p[2].get("name") for p in pool}:
             continue
         if former_office == target_office:
             continue
         if target_office == "Representative" and not person_can_run_for_representative(person, target_city):
             continue
         if target_office in ("Governor", "Senator") and not person_can_run_for_governor_or_senate(person, target_state):
             continue
         refresh_person_age(person, current_year)
         if person.get("age", 0) >= 85:
             continue
         pool.append(("term_limited_" + former_office.lower(), person.get("name"), person))
 # Outsider.
 if (
     not pool
     or
     random.random() < 0.42
 ):
     if target_office == "Representative":
         candidate = generate_candidate(
             party,
             "Outsider",
             target_state,
             target_city
         )
     elif target_office in (
         "Governor",
         "Senator"
     ):
         candidate = generate_candidate(
             party,
             "Outsider",
             target_state,
             random_city_in_state(target_state)
         )
     else:
         candidate = generate_candidate(
             party,
             "Outsider",
             None,
             None
         )
     reserve_candidate(
         candidate
     )
     return candidate, None
 office, key, person = random.choice(
     pool
 )
 candidate = copy_person(
     person
 )
 candidate["career"] = (
     "Former " +
     office_display_name(
         office
     )
 )
 reserve_candidate(
     candidate
 )
 return (
     candidate,
     person["name"]
 )
# ============================================================
# INCUMBENT / CANDIDATE SETUP
# ============================================================
def get_candidates(
 store,
 key,
 office,
 environment,
 allowed_sources,
 target_state=None,
 target_city=None
):
 incumbent = store.get(
     key
 )
 democratic = None
 republican = None
 status = "Open seat"
 # --------------------------------------------------------
 # INCUMBENT
 # --------------------------------------------------------
 if incumbent is not None:
     refresh_person_age(incumbent, current_year)
     incumbent[
         "last_election_checked"
     ] = current_year
     # Governor / President term limits.
     if term_limit_reached(
         incumbent,
         office
     ):
         status = (
             incumbent["name"] +
             " is term-limited"
         )
         incumbent["term_limited_office"] = office
         incumbent["career"] = "Former " + office
         register_politician(incumbent)
         history["politicians"][incumbent["name"]]["term_limited_office"] = office
         del store[key]
         incumbent = None
     elif incumbent_retires(
         incumbent
     ):
         status = (
             incumbent["name"] +
             " retired"
         )
         mark_politician_retired(incumbent)
         registry = history.get("politicians", {}).get(incumbent.get("name"))
         if registry is not None:
             mark_politician_retired(registry)
         del store[key]
         incumbent = None
     elif candidate_already_used(
         incumbent
     ):
         # They chose another race earlier this year.
         status = (
             incumbent["name"] +
             " is running for another office"
         )
         incumbent = None
     else:
         incumbent["approval"] = (
             approval_rating(
                 incumbent,
                 environment
             )
         )
         status = (
             incumbent["name"] +
             " is running for re-election "
             "(approval " +
             str(
                 round(
                     incumbent[
                         "approval"
                     ],
                     1
                 )
             ) +
             "%)"
         )
         candidate = copy_person(
             incumbent
         )
         reserve_candidate(
             candidate
         )
         if candidate["party"] == "Democrat":
             democratic = candidate
         else:
             republican = candidate
 # --------------------------------------------------------
 # DEMOCRAT
 # --------------------------------------------------------
 if democratic is None:
     democratic, promoted_name = (
         choose_candidate_from_pool(
             "Democrat",
             office,
             allowed_sources,
             target_state,
             target_city
         )
     )
 else:
     promoted_name = None
 democratic_promoted = promoted_name
 # --------------------------------------------------------
 # REPUBLICAN
 # --------------------------------------------------------
 if republican is None:
     republican, promoted_name = (
         choose_candidate_from_pool(
             "Republican",
             office,
             allowed_sources,
             target_state,
             target_city
         )
     )
 else:
     promoted_name = None
 republican_promoted = promoted_name
 promoted = []
 if democratic_promoted:
     promoted.append(
         democratic_promoted
     )
 if republican_promoted:
     promoted.append(
         republican_promoted
     )
 return (
     democratic,
     republican,
     status,
     incumbent,
     promoted
 )
# ============================================================
# ELECTION ENGINE
# ============================================================
def simulate_election(
 democrat,
 republican,
 environment,
 incumbent=None,
 office="Representative",
 cities=None
):
 if cities is None:
     cities = list(
         CITY_BASELINES.keys()
     )
 d_votes = 0
 r_votes = 0
 original_d = 0
 original_r = 0
 original_i = 0
 d_inc = 0.0
 r_inc = 0.0
 if incumbent is not None:
     advantage = (
         incumbent_advantage(
             incumbent[
                 "terms"
             ],
             office
         )
     )
     approval_effect = (
         incumbent.get(
             "approval",
             50.0
         ) -
         50.0
     ) * 0.20
     if incumbent["party"] == "Democrat":
         d_inc = (
             advantage +
             approval_effect
         )
     else:
         r_inc = (
             advantage +
             approval_effect
         )
 quality_effect = (
     democrat["quality"] -
     republican["quality"]
 ) * 0.16
 national_effect = (
     environment *
     1.15
 )
 d_total_effect = (
     quality_effect +
     national_effect +
     d_inc
 )
 r_total_effect = (
     -quality_effect -
     national_effect +
     r_inc
 )
 for city in cities:
     voters = (
         create_registered_voters(
             city
         )
     )
     d_base = voters[
         "registered_democrats"
     ]
     r_base = voters[
         "registered_republicans"
     ]
     independents = voters[
         "independents"
     ]
     original_d += d_base
     original_r += r_base
     original_i += independents
     d_defection = max(
         -0.015,
         min(
             0.015,
             -d_total_effect / 900.0 +
             random.uniform(
                 -0.003,
                 0.003
             )
         )
     )
     r_defection = max(
         -0.015,
         min(
             0.015,
             -r_total_effect / 900.0 +
             random.uniform(
                 -0.003,
                 0.003
             )
         )
     )
     if d_defection >= 0:
         moved = round(
             d_base *
             d_defection
         )
         d_base -= moved
         r_base += moved
     else:
         moved = round(
             r_base *
             abs(
                 d_defection
             )
         )
         r_base -= moved
         d_base += moved
     if r_defection >= 0:
         moved = round(
             r_base *
             r_defection
         )
         r_base -= moved
         d_base += moved
     else:
         moved = round(
             d_base *
             abs(
                 r_defection
             )
         )
         d_base -= moved
         r_base += moved
     independent_score = (
         quality_effect * 1.05 +
         national_effect * 1.10 +
         d_inc -
         r_inc +
         random.uniform(
             -7.0,
             7.0
         )
     )
     d_independent_pct = max(
         0.0,
         min(
             100.0,
             50.0 +
             independent_score
         )
     )
     d_independent = round(
         independents *
         d_independent_pct /
         100.0
     )
     d_votes += (
         d_base +
         d_independent
     )
     r_votes += (
         r_base +
         independents -
         d_independent
     )
 total = (
     d_votes +
     r_votes
 )
 d_pct = (
     d_votes *
     100.0 /
     total
     if total
     else 50.0
 )
 r_pct = (
     r_votes *
     100.0 /
     total
     if total
     else 50.0
 )
 # Prevent ties: if the simulated vote totals are exactly equal,
 # break the tie with one randomly assigned deciding vote. This keeps
 # every election decisive while changing the result by the minimum
 # possible amount.
 if d_votes == r_votes:
     if random.choice([True, False]):
         d_votes += 1
     else:
         r_votes += 1
     total = d_votes + r_votes
     d_pct = d_votes * 100.0 / total
     r_pct = r_votes * 100.0 / total
 margin = abs(
     d_pct -
     r_pct
 )
 if d_votes > r_votes:
     winner = democrat
     winner_party = "Democrat"
 else:
     winner = republican
     winner_party = "Republican"
 return {
     "democrat": democrat,
     "republican": republican,
     "democratic_votes": d_votes,
     "republican_votes": r_votes,
     "democratic_percent": d_pct,
     "republican_percent": r_pct,
     "original_democratic": original_d,
     "original_republican": original_r,
     "original_independent": original_i,
     "winner": winner,
     "winner_party": winner_party,
     "margin": margin
 }
# ============================================================
# SAVE OFFICEHOLDER
# ============================================================
def save_officeholder(
 store,
 key,
 winner,
 previous,
 office,
 next_election,
 winning_percent
):
 if (
     previous
     and
     winner["name"] == previous["name"]
 ):
     terms = (
         previous[
             "terms"
         ] +
         1
     )
     first_elected = (
         previous[
             "first_elected"
         ]
     )
 else:
     terms = 1
     first_elected = current_year
 if previous and previous["name"] != winner["name"]:
     close_seat_holder(office, key, previous["name"])
 refresh_person_age(winner, current_year)
 winner_record = copy_person(
     winner
 )
 winner_record.update({
     "terms": terms,
     "first_elected":
         first_elected,
     "last_elected":
         current_year,
     "next_election":
         next_election,
     "last_election_percent":
         winning_percent,
     "office":
         office,
     "approval":
         approval_rating(
             winner,
             0.0
         ),
     "last_election_checked":
         current_year
 })
 register_politician(
     winner_record
 )
 record_seat_holder(
     winner_record,
     office,
     key
 )
 store[key] = winner_record
# ============================================================
# PROMOTION / OFFICE REMOVAL
# ============================================================
def move_winner_to_new_office(
 winner,
 target_office
):
 current_office, key, record = (
     find_current_office(
         winner["name"]
     )
 )
 if current_office is None:
     return
 # Senator leaving office requires special election.
 if (
     current_office == "senators"
     and
     target_office != "Senator"
 ):
     senator_resigns_for_new_office(
         winner
     )
     return
 # Any other office is simply vacated.
 remove_person_from_all_offices(
     winner["name"]
 )
# ============================================================
# REPRESENTATIVE
# ============================================================
def simulate_representative(
 city,
 environment
):
 store = history[
     "representatives"
 ]
 previous_party = None
 if city in store:
     previous_party = store[city].get("party")
 state = CITY_TO_STATE[
     city
 ]
 (
     d,
     r,
     status,
     incumbent,
     promoted
 ) = get_candidates(
     store,
     city,
     "Representative",
     environment,
     [],
     state,
     city
 )
 result = simulate_election(
     d,
     r,
     environment,
     incumbent,
     "Representative",
     [city]
 )
 result[
     "incumbent_status"
 ] = status
 result[
     "previous_party"
 ] = previous_party
 result[
     "promoted_people"
 ] = promoted
 if result["winner"] is not None:
     winner = result[
         "winner"
     ]
     # Representatives remain tied to city/state.
     winner[
         "home_state"
     ] = state
     winner[
         "home_city"
     ] = city
     move_winner_to_new_office(
         winner,
         "Representative"
     )
     winning_percent = (
         result[
             "democratic_percent"
         ]
         if winner["party"] == "Democrat"
         else
         result[
             "republican_percent"
         ]
     )
     save_officeholder(
         store,
         city,
         winner,
         incumbent,
         "Representative",
         current_year + 2,
         winning_percent
     )
 # Every representative election is permanently recorded by city seat.
 record_election("Representative", city, result)
 return result
# ============================================================
# GOVERNOR
# ============================================================
def simulate_governor(
 state,
 environment
):
 store = history[
     "governors"
 ]
 (
     d,
     r,
     status,
     incumbent,
     promoted
 ) = get_candidates(
     store,
     state,
     "Governor",
     environment,
     ["representatives"],
     state,
     None
 )
 result = simulate_election(
     d,
     r,
     environment,
     incumbent,
     "Governor",
     list(
         CITY_POPULATIONS[
             state
         ].keys()
     )
 )
 result[
     "incumbent_status"
 ] = status
 result[
     "promoted_people"
 ] = promoted
 if result["winner"] is not None:
     winner = result[
         "winner"
     ]
     winner[
         "home_state"
     ] = state
     # Governor can have no fixed city requirement.
     # Preserve original home city if they already have one.
     move_winner_to_new_office(
         winner,
         "Governor"
     )
     winning_percent = (
         result[
             "democratic_percent"
         ]
         if winner["party"] == "Democrat"
         else
         result[
             "republican_percent"
         ]
     )
     save_officeholder(
         store,
         state,
         winner,
         incumbent,
         "Governor",
         current_year + 4,
         winning_percent
     )
 # Every governor election is permanently recorded by state.
 record_election("Governor", state, result)
 return result
# ============================================================
# SENATOR
# ============================================================
def simulate_senator(
 state,
 seat,
 environment,
 special_term_end=None
):
 key = senate_key(
     state,
     seat
 )
 store = history[
     "senators"
 ]
 (
     d,
     r,
     status,
     incumbent,
     promoted
 ) = get_candidates(
     store,
     key,
     "Senator",
     environment,
     [
         "representatives",
         "governors"
     ],
     state,
     None
 )
 result = simulate_election(
     d,
     r,
     environment,
     incumbent,
     "Senator",
     list(
         CITY_POPULATIONS[
             state
         ].keys()
     )
 )
 result[
     "incumbent_status"
 ] = status
 result[
     "promoted_people"
 ] = promoted
 if result["winner"] is not None:
     winner = result[
         "winner"
     ]
     winner[
         "home_state"
     ] = state
     move_winner_to_new_office(
         winner,
         "Senator"
     )
     winning_percent = (
         result[
             "democratic_percent"
         ]
         if winner["party"] == "Democrat"
         else
         result[
             "republican_percent"
         ]
     )
     next_election = (
         special_term_end
         if special_term_end is not None
         else current_year + 6
     )
     save_officeholder(
         store,
         key,
         winner,
         incumbent,
         "Senator",
         next_election,
         winning_percent
     )
     # Remove special election marker.
     if key in history[
         "special_senate_elections"
     ]:
         del history[
             "special_senate_elections"
         ][key]
 # Every regular or special Senate election is permanently recorded by seat.
 record_election("Senator", key, result)
 return result
# ============================================================
# PRESIDENT
# ============================================================
def choose_vice_president(president):
    """Choose a VP candidate who is guaranteed to share the President's party."""
    party = president["party"]
    existing = history.get("vice_president")
    if (
        existing
        and existing.get("party") == party
        and existing.get("name") != president.get("name")
        and not candidate_already_used(existing)
    ):
        vp = copy_person(existing)
        vp["career"] = "Vice President"
        reserve_candidate(vp)
        return vp
    pool = []
    seen = set()
    for office, key, person in all_officeholders():
        if person.get("party") != party:
            continue
        if person.get("name") == president.get("name"):
            continue
        if person.get("name") in seen or candidate_already_used(person):
            continue
        refresh_person_age(person, current_year)
        if person.get("age", 0) >= 85:
            continue
        seen.add(person.get("name"))
        pool.append(person)
    if pool and random.random() >= 0.42:
        vp = copy_person(random.choice(pool))
    else:
        vp = generate_candidate(party, "Vice President", None, None)
    vp["career"] = "Vice President"
    reserve_candidate(vp)
    return vp
def save_vice_president(vp, previous=None):
    terms = 1
    first_elected = current_year
    if previous and previous.get("name") == vp.get("name"):
        terms = previous.get("terms", 0) + 1
        first_elected = previous.get("first_elected", current_year)
    if previous and previous.get("name") != vp.get("name"):
        close_seat_holder("Vice President", "Republic of Oregon", previous.get("name"))
    record = copy_person(vp)
    record.update({
        "terms": terms,
        "first_elected": first_elected,
        "last_elected": current_year,
        "next_election": current_year + 4,
        "last_election_percent": None,
        "office": "Vice President",
        "approval": approval_rating(vp, 0.0),
        "last_election_checked": current_year
    })
    register_politician(record)
    record_seat_holder(record, "Vice President", "Republic of Oregon")
    history["vice_president"] = record
def simulate_president(
 environment
):
 incumbent = history.get(
     "president"
 )
 temp_store = (
     {
         "national":
             incumbent
     }
     if incumbent
     else {}
 )
 (
     d,
     r,
     status,
     incumbent,
     promoted
 ) = get_candidates(
     temp_store,
     "national",
     "President",
     environment,
     [
         "representatives",
         "governors",
         "senators"
     ],
     None,
     None
 )
 result = simulate_election(
     d,
     r,
     environment,
     incumbent,
     "President",
     list(
         CITY_BASELINES.keys()
     )
 )
 result[
     "incumbent_status"
 ] = status
 result[
     "promoted_people"
 ] = promoted
 if result["winner"] is not None:
     winner = result[
         "winner"
     ]
     # A President may come from any state,
     # but their existing home_state is preserved.
     move_winner_to_new_office(
         winner,
         "President"
     )
     winning_percent = (
         result[
             "democratic_percent"
         ]
         if winner["party"] == "Democrat"
         else
         result[
             "republican_percent"
         ]
     )
     previous = incumbent
     record = {}
     save_officeholder(
         record,
         "national",
         winner,
         previous,
         "President",
         current_year + 4,
         winning_percent
     )
     history[
         "president"
     ] = record[
         "national"
     ]
     # Vice President is elected on the same ticket and is always the
     # same party as the presidential winner.
     previous_vp = history.get("vice_president")
     vp = choose_vice_president(winner)
     if not (previous_vp and previous_vp.get("name") == vp.get("name")):
         move_winner_to_new_office(vp, "Vice President")
     save_vice_president(vp, previous_vp)
     result["vice_president"] = history.get("vice_president")
 # Every presidential election is permanently recorded nationally.
 record_election("President", "Republic of Oregon", result)
 return result
# ============================================================
# DISPLAY HELPERS
# ============================================================
def classify_margin(
 margin
):
 if margin == 0:
     return "TIE"
 if margin < 2.5:
     return "Very Close"
 if margin < 7.5:
     return "Lean"
 if margin < 15:
     return "Likely"
 return "Solid"
def print_candidate(
 candidate,
 votes,
 percent
):
 print(
     candidate["name"] +
     " (" +
     candidate["party"] +
     ")"
 )
 print(
     "Birth year: " +
     str(candidate.get("birth_year", current_year - candidate.get("age", 0))) +
     "; Age: " +
     str(candidate["age"]) +
     "; Quality: " +
     str(
         candidate["quality"]
     ) +
     "; Career: " +
     candidate.get(
         "career",
         "Outsider"
     ) +
     "; Home state: " +
     str(
         candidate.get(
             "home_state"
         )
     ) +
     "; Votes: " +
     str(votes) +
     "; Percent: " +
     str(
         round(
             percent,
             1
         )
     ) +
     "%"
 )
def print_race(
 title,
 result
):
 print(
     "\n" +
     title
 )
 print(
     "Incumbency: " +
     result[
         "incumbent_status"
     ]
 )
 if result.get(
     "promoted_people"
 ):
     print(
         "Career move: " +
         ", ".join(
             result[
                 "promoted_people"
             ]
         )
     )
 print()
 print_candidate(
     result[
         "democrat"
     ],
     result[
         "democratic_votes"
     ],
     result[
         "democratic_percent"
     ]
 )
 print()
 print_candidate(
     result[
         "republican"
     ],
     result[
         "republican_votes"
     ],
     result[
         "republican_percent"
     ]
 )
 print()
 if result[
     "winner"
 ] is None:
     print(
         "WINNER: TIE"
     )
 else:
     print(
         "WINNER: " +
         result[
             "winner"
         ]["name"]
     )
     print(
         "PARTY: " +
         result[
             "winner_party"
         ]
     )
 print(
     "MARGIN: " +
     str(
         round(
             result[
                 "margin"
             ],
             1
         )
     ) +
     "%"
 )
 print(
     "CLASSIFICATION: " +
     classify_margin(
         result[
             "margin"
         ]
     )
 )
# ============================================================
# SVG ELECTION MAP
# ============================================================
# Exact territory geometry for the Oregon world (Oregon_Cities.svg): one path per city,
# 1 unit = 1 WorldBox zone (8x8 tiles), south edge at the bottom.
# This is presentation data only; election data and election logic are untouched.
SVG_VIEW_W = 94
SVG_VIEW_H = 71
CITY_SVG_PATHS = {'Seaside': 'M 3,8 L 4,8 L 4,7 L 5,7 L 6,7 L 7,7 L 7,8 L 8,8 L 9,8 L 10,8 L 11,8 L 12,8 L 13,8 L 13,9 L 13,10 L 12,10 L 12,11 L 11,11 L 11,12 L 11,13 L 11,14 L 11,15 L 11,16 L 11,17 L 10,17 L 9,17 L 9,18 L 8,18 L 7,18 L 6,18 L 6,19 L 5,19 L 5,20 L 4,20 L 4,19 L 4,18 L 4,17 L 4,16 L 3,16 L 3,15 L 3,14 L 4,14 L 4,13 L 4,12 L 4,11 L 4,10 L 3,10 L 3,9 Z', 'Astoria': 'M 0,0 L 1,0 L 2,0 L 2,1 L 3,1 L 4,1 L 5,1 L 5,2 L 6,2 L 6,3 L 7,3 L 8,3 L 9,3 L 10,3 L 10,2 L 11,2 L 12,2 L 13,2 L 14,2 L 15,2 L 16,2 L 16,3 L 16,4 L 16,5 L 16,6 L 16,7 L 15,7 L 14,7 L 13,7 L 13,8 L 12,8 L 11,8 L 10,8 L 9,8 L 8,8 L 7,8 L 7,7 L 6,7 L 5,7 L 4,7 L 4,8 L 3,8 L 3,7 L 2,7 L 2,6 L 2,5 L 1,5 L 1,4 L 1,3 L 0,3 L 0,2 L 0,1 Z', 'Clatsankie': 'M 15,7 L 16,7 L 16,6 L 16,5 L 16,4 L 16,3 L 16,2 L 17,2 L 18,2 L 19,2 L 20,2 L 20,3 L 21,3 L 22,3 L 23,3 L 24,3 L 24,4 L 25,4 L 25,5 L 26,5 L 26,6 L 27,6 L 27,7 L 27,8 L 26,8 L 26,9 L 25,9 L 24,9 L 24,10 L 23,10 L 23,11 L 22,11 L 21,11 L 21,12 L 20,12 L 19,12 L 19,11 L 19,10 L 19,9 L 18,9 L 17,9 L 16,9 L 16,8 L 15,8 Z', 'Vernonia': 'M 11,11 L 12,11 L 12,10 L 13,10 L 13,9 L 13,8 L 13,7 L 14,7 L 15,7 L 15,8 L 16,8 L 16,9 L 17,9 L 18,9 L 19,9 L 19,10 L 19,11 L 19,12 L 20,12 L 21,12 L 21,11 L 22,11 L 22,12 L 22,13 L 22,14 L 22,15 L 21,15 L 21,16 L 20,16 L 19,16 L 19,17 L 18,17 L 18,18 L 17,18 L 17,19 L 16,19 L 15,19 L 14,19 L 14,18 L 13,18 L 12,18 L 12,17 L 11,17 L 11,16 L 11,15 L 11,14 L 11,13 L 11,12 Z', 'Portland': 'M 22,13 L 23,13 L 23,12 L 23,11 L 23,10 L 24,10 L 24,9 L 25,9 L 26,9 L 27,9 L 28,9 L 28,10 L 29,10 L 29,9 L 30,9 L 31,9 L 32,9 L 33,9 L 34,9 L 34,8 L 35,8 L 35,9 L 35,10 L 36,10 L 36,11 L 36,12 L 36,13 L 36,14 L 35,14 L 35,15 L 34,15 L 34,16 L 33,16 L 33,15 L 32,15 L 31,15 L 30,15 L 30,16 L 29,16 L 28,16 L 27,16 L 26,16 L 26,17 L 25,17 L 25,16 L 24,16 L 24,15 L 23,15 L 22,15 L 22,14 Z', 'McMinnville': 'M 17,18 L 18,18 L 18,17 L 19,17 L 19,16 L 20,16 L 21,16 L 21,15 L 22,15 L 23,15 L 24,15 L 24,16 L 25,16 L 25,17 L 25,18 L 25,19 L 24,19 L 24,20 L 25,20 L 25,21 L 26,21 L 26,22 L 25,22 L 24,22 L 23,22 L 22,22 L 21,22 L 20,22 L 20,23 L 19,23 L 18,23 L 17,23 L 17,22 L 17,21 L 17,20 L 17,19 Z', 'Tillamook': 'M 5,19 L 6,19 L 6,18 L 7,18 L 8,18 L 9,18 L 9,17 L 10,17 L 11,17 L 12,17 L 12,18 L 13,18 L 14,18 L 14,19 L 15,19 L 16,19 L 17,19 L 17,20 L 17,21 L 17,22 L 16,22 L 16,23 L 16,24 L 16,25 L 15,25 L 15,26 L 14,26 L 14,27 L 13,27 L 13,26 L 12,26 L 12,25 L 11,25 L 10,25 L 9,25 L 8,25 L 7,25 L 6,25 L 5,25 L 5,24 L 5,23 L 5,22 L 5,21 L 5,20 Z', 'Salem': 'M 13,27 L 14,27 L 14,26 L 15,26 L 15,25 L 16,25 L 16,24 L 16,23 L 17,23 L 18,23 L 19,23 L 20,23 L 20,22 L 21,22 L 22,22 L 23,22 L 24,22 L 25,22 L 26,22 L 27,22 L 28,22 L 29,22 L 30,22 L 31,22 L 31,23 L 32,23 L 32,22 L 33,22 L 34,22 L 35,22 L 35,23 L 36,23 L 37,23 L 37,24 L 38,24 L 38,25 L 38,26 L 37,26 L 37,27 L 36,27 L 36,28 L 36,29 L 36,30 L 35,30 L 35,31 L 35,32 L 35,33 L 34,33 L 33,33 L 32,33 L 31,33 L 30,33 L 30,34 L 29,34 L 29,33 L 29,32 L 29,31 L 29,30 L 28,30 L 28,29 L 28,28 L 28,27 L 27,27 L 26,27 L 26,26 L 25,26 L 24,26 L 23,26 L 23,27 L 23,28 L 23,29 L 22,29 L 22,30 L 21,30 L 21,31 L 20,31 L 19,31 L 18,31 L 17,31 L 16,31 L 15,31 L 14,31 L 13,31 L 13,30 L 13,29 L 13,28 Z', 'Albany': 'M 18,37 L 19,37 L 19,36 L 19,35 L 19,34 L 19,33 L 19,32 L 19,31 L 20,31 L 21,31 L 21,30 L 22,30 L 22,29 L 23,29 L 23,28 L 23,27 L 23,26 L 24,26 L 25,26 L 26,26 L 26,27 L 27,27 L 28,27 L 28,28 L 28,29 L 28,30 L 29,30 L 29,31 L 29,32 L 29,33 L 29,34 L 29,35 L 28,35 L 27,35 L 27,36 L 27,37 L 26,37 L 26,38 L 25,38 L 25,39 L 24,39 L 23,39 L 23,40 L 22,40 L 21,40 L 21,41 L 20,41 L 19,41 L 19,40 L 19,39 L 18,39 L 18,38 Z', 'Oregon City': 'M 24,19 L 25,19 L 25,18 L 25,17 L 26,17 L 26,16 L 27,16 L 28,16 L 29,16 L 30,16 L 30,15 L 31,15 L 32,15 L 33,15 L 33,16 L 34,16 L 34,15 L 35,15 L 36,15 L 37,15 L 38,15 L 38,16 L 39,16 L 39,17 L 40,17 L 40,18 L 40,19 L 40,20 L 39,20 L 39,21 L 39,22 L 39,23 L 38,23 L 38,24 L 37,24 L 37,23 L 36,23 L 35,23 L 35,22 L 34,22 L 33,22 L 32,22 L 32,23 L 31,23 L 31,22 L 30,22 L 29,22 L 28,22 L 27,22 L 26,22 L 26,21 L 25,21 L 25,20 L 24,20 Z', 'Gresham': 'M 35,8 L 36,8 L 37,8 L 37,7 L 38,7 L 39,7 L 40,7 L 41,7 L 41,8 L 41,9 L 41,10 L 40,10 L 40,11 L 40,12 L 40,13 L 41,13 L 41,14 L 42,14 L 43,14 L 43,15 L 44,15 L 44,16 L 45,16 L 45,17 L 46,17 L 47,17 L 47,16 L 48,16 L 48,17 L 48,18 L 48,19 L 49,19 L 49,20 L 49,21 L 49,22 L 50,22 L 50,23 L 50,24 L 49,24 L 48,24 L 47,24 L 46,24 L 45,24 L 45,23 L 45,22 L 44,22 L 44,21 L 43,21 L 43,20 L 43,19 L 42,19 L 41,19 L 40,19 L 40,18 L 40,17 L 39,17 L 39,16 L 38,16 L 38,15 L 37,15 L 36,15 L 35,15 L 35,14 L 36,14 L 36,13 L 36,12 L 36,11 L 36,10 L 35,10 L 35,9 Z', 'Lincoln City': 'M 4,31 L 5,31 L 5,30 L 5,29 L 5,28 L 5,27 L 5,26 L 5,25 L 6,25 L 7,25 L 8,25 L 9,25 L 10,25 L 11,25 L 12,25 L 12,26 L 13,26 L 13,27 L 13,28 L 13,29 L 13,30 L 13,31 L 13,32 L 13,33 L 13,34 L 12,34 L 12,33 L 11,33 L 11,32 L 10,32 L 9,32 L 8,32 L 7,32 L 7,33 L 6,33 L 5,33 L 5,34 L 4,34 L 4,33 L 4,32 Z', 'Corvallis': 'M 12,38 L 13,38 L 13,37 L 13,36 L 13,35 L 13,34 L 13,33 L 13,32 L 13,31 L 14,31 L 15,31 L 16,31 L 17,31 L 18,31 L 19,31 L 19,32 L 19,33 L 19,34 L 19,35 L 19,36 L 19,37 L 18,37 L 18,38 L 18,39 L 19,39 L 19,40 L 19,41 L 20,41 L 20,42 L 19,42 L 19,43 L 19,44 L 19,45 L 19,46 L 18,46 L 17,46 L 16,46 L 15,46 L 14,46 L 14,47 L 13,47 L 13,48 L 12,48 L 12,47 L 12,46 L 12,45 L 12,44 L 12,43 L 12,42 L 12,41 L 12,40 L 12,39 Z', 'Hood River': 'M 40,10 L 41,10 L 41,9 L 41,8 L 41,7 L 42,7 L 42,8 L 43,8 L 44,8 L 45,8 L 46,8 L 47,8 L 48,8 L 48,9 L 48,10 L 48,11 L 48,12 L 48,13 L 48,14 L 49,14 L 49,15 L 49,16 L 48,16 L 47,16 L 47,17 L 46,17 L 45,17 L 45,16 L 44,16 L 44,15 L 43,15 L 43,14 L 42,14 L 41,14 L 41,13 L 40,13 L 40,12 L 40,11 Z', 'Newport': 'M 4,34 L 5,34 L 5,33 L 6,33 L 7,33 L 7,32 L 8,32 L 9,32 L 10,32 L 11,32 L 11,33 L 12,33 L 12,34 L 13,34 L 13,35 L 13,36 L 13,37 L 13,38 L 12,38 L 12,39 L 11,39 L 10,39 L 9,39 L 8,39 L 7,39 L 6,39 L 5,39 L 4,39 L 4,38 L 4,37 L 4,36 L 4,35 Z', 'Eugene': 'M 13,47 L 14,47 L 14,46 L 15,46 L 16,46 L 17,46 L 18,46 L 19,46 L 19,45 L 19,44 L 19,43 L 19,42 L 20,42 L 20,41 L 21,41 L 21,40 L 22,40 L 23,40 L 23,39 L 24,39 L 25,39 L 25,38 L 26,38 L 26,37 L 27,37 L 27,36 L 27,35 L 28,35 L 29,35 L 29,36 L 30,36 L 30,37 L 30,38 L 30,39 L 30,40 L 30,41 L 29,41 L 29,42 L 30,42 L 30,43 L 31,43 L 31,44 L 31,45 L 31,46 L 30,46 L 30,47 L 30,48 L 30,49 L 30,50 L 31,50 L 31,51 L 31,52 L 31,53 L 30,53 L 29,53 L 29,54 L 28,54 L 28,55 L 28,56 L 28,57 L 27,57 L 27,58 L 26,58 L 26,59 L 26,60 L 25,60 L 25,61 L 24,61 L 24,62 L 23,62 L 22,62 L 22,63 L 21,63 L 20,63 L 19,63 L 19,62 L 19,61 L 20,61 L 20,60 L 20,59 L 20,58 L 20,57 L 20,56 L 19,56 L 18,56 L 18,55 L 19,55 L 19,54 L 19,53 L 19,52 L 19,51 L 19,50 L 18,50 L 18,51 L 17,51 L 16,51 L 15,51 L 14,51 L 14,50 L 14,49 L 13,49 L 13,48 Z', 'The Dalles': 'M 48,8 L 49,8 L 50,8 L 50,7 L 51,7 L 52,7 L 52,6 L 53,6 L 54,6 L 55,6 L 55,7 L 56,7 L 56,8 L 56,9 L 56,10 L 56,11 L 56,12 L 57,12 L 57,13 L 58,13 L 58,14 L 59,14 L 59,15 L 60,15 L 61,15 L 61,16 L 60,16 L 59,16 L 58,16 L 58,17 L 58,18 L 57,18 L 57,19 L 57,20 L 56,20 L 55,20 L 55,21 L 54,21 L 54,22 L 53,22 L 52,22 L 51,22 L 50,22 L 49,22 L 49,21 L 49,20 L 49,19 L 48,19 L 48,18 L 48,17 L 48,16 L 49,16 L 49,15 L 49,14 L 48,14 L 48,13 L 48,12 L 48,11 L 48,10 L 48,9 Z', 'Boardman': 'M 50,22 L 51,22 L 52,22 L 53,22 L 54,22 L 54,21 L 55,21 L 55,20 L 56,20 L 57,20 L 57,19 L 57,18 L 58,18 L 58,17 L 58,16 L 59,16 L 60,16 L 61,16 L 61,15 L 60,15 L 59,15 L 59,14 L 58,14 L 58,13 L 57,13 L 57,12 L 56,12 L 56,11 L 56,10 L 56,9 L 56,8 L 56,7 L 55,7 L 55,6 L 56,6 L 57,6 L 57,5 L 58,5 L 59,5 L 60,5 L 61,5 L 62,5 L 63,5 L 63,6 L 63,7 L 64,7 L 64,8 L 64,9 L 64,10 L 64,11 L 64,12 L 64,13 L 64,14 L 64,15 L 64,16 L 63,16 L 63,17 L 63,18 L 63,19 L 64,19 L 64,20 L 65,20 L 65,21 L 64,21 L 63,21 L 62,21 L 61,21 L 61,22 L 61,23 L 60,23 L 59,23 L 59,24 L 58,24 L 57,24 L 57,25 L 56,25 L 56,26 L 55,26 L 54,26 L 54,25 L 53,25 L 53,24 L 52,24 L 51,24 L 50,24 L 50,23 Z', 'Florence': 'M 2,45 L 3,45 L 3,44 L 3,43 L 3,42 L 3,41 L 4,41 L 4,40 L 4,39 L 5,39 L 6,39 L 7,39 L 8,39 L 9,39 L 10,39 L 11,39 L 12,39 L 12,40 L 12,41 L 12,42 L 12,43 L 12,44 L 12,45 L 12,46 L 11,46 L 10,46 L 9,46 L 8,46 L 7,46 L 6,46 L 5,46 L 5,47 L 4,47 L 4,46 L 3,46 L 2,46 Z', 'Coos Bay': 'M 1,50 L 2,50 L 2,49 L 2,48 L 2,47 L 2,46 L 3,46 L 4,46 L 4,47 L 5,47 L 5,46 L 6,46 L 7,46 L 8,46 L 9,46 L 10,46 L 11,46 L 12,46 L 12,47 L 12,48 L 13,48 L 13,49 L 14,49 L 14,50 L 14,51 L 15,51 L 16,51 L 17,51 L 18,51 L 18,50 L 19,50 L 19,51 L 19,52 L 19,53 L 19,54 L 19,55 L 18,55 L 18,56 L 17,56 L 17,57 L 16,57 L 15,57 L 15,56 L 16,56 L 16,55 L 15,55 L 14,55 L 13,55 L 12,55 L 11,55 L 10,55 L 9,55 L 8,55 L 7,55 L 7,54 L 6,54 L 5,54 L 4,54 L 3,54 L 3,53 L 2,53 L 2,52 L 1,52 L 1,51 Z', 'Hermiston': 'M 53,26 L 54,26 L 55,26 L 56,26 L 56,25 L 57,25 L 57,24 L 58,24 L 59,24 L 59,23 L 60,23 L 61,23 L 61,22 L 61,21 L 62,21 L 63,21 L 64,21 L 65,21 L 65,20 L 64,20 L 64,19 L 63,19 L 63,18 L 63,17 L 63,16 L 64,16 L 64,15 L 64,14 L 64,13 L 64,12 L 64,11 L 64,10 L 64,9 L 64,8 L 64,7 L 63,7 L 63,6 L 63,5 L 63,4 L 64,4 L 65,4 L 65,3 L 66,3 L 67,3 L 67,2 L 68,2 L 69,2 L 70,2 L 70,3 L 70,4 L 70,5 L 70,6 L 69,6 L 69,7 L 69,8 L 69,9 L 69,10 L 69,11 L 69,12 L 69,13 L 69,14 L 69,15 L 69,16 L 69,17 L 70,17 L 70,18 L 69,18 L 68,18 L 67,18 L 67,19 L 67,20 L 68,20 L 68,21 L 68,22 L 69,22 L 69,23 L 69,24 L 68,24 L 68,25 L 68,26 L 67,26 L 66,26 L 66,27 L 65,27 L 64,27 L 63,27 L 63,26 L 62,26 L 61,26 L 60,26 L 60,27 L 59,27 L 59,28 L 59,29 L 58,29 L 58,30 L 58,31 L 58,32 L 58,33 L 57,33 L 56,33 L 55,33 L 54,33 L 54,32 L 54,31 L 54,30 L 54,29 L 54,28 L 53,28 L 53,27 Z', 'La Grande': 'M 72,18 L 73,18 L 73,17 L 73,16 L 73,15 L 73,14 L 73,13 L 73,12 L 73,11 L 74,11 L 74,10 L 74,9 L 74,8 L 75,8 L 76,8 L 77,8 L 78,8 L 79,8 L 79,9 L 80,9 L 81,9 L 81,10 L 81,11 L 82,11 L 83,11 L 83,12 L 83,13 L 84,13 L 84,14 L 84,15 L 84,16 L 84,17 L 84,18 L 84,19 L 85,19 L 85,20 L 84,20 L 84,21 L 84,22 L 83,22 L 83,23 L 82,23 L 82,24 L 81,24 L 81,25 L 81,26 L 80,26 L 80,27 L 80,28 L 79,28 L 79,27 L 78,27 L 78,28 L 78,29 L 77,29 L 76,29 L 75,29 L 75,28 L 76,28 L 76,27 L 76,26 L 76,25 L 75,25 L 75,24 L 76,24 L 76,23 L 76,22 L 76,21 L 75,21 L 75,20 L 74,20 L 73,20 L 72,20 L 72,19 Z', 'Pendleton': 'M 65,27 L 66,27 L 66,26 L 67,26 L 68,26 L 68,25 L 68,24 L 69,24 L 69,23 L 69,22 L 68,22 L 68,21 L 68,20 L 67,20 L 67,19 L 67,18 L 68,18 L 69,18 L 70,18 L 70,17 L 69,17 L 69,16 L 69,15 L 69,14 L 69,13 L 69,12 L 69,11 L 69,10 L 69,9 L 69,8 L 69,7 L 69,6 L 70,6 L 71,6 L 72,6 L 73,6 L 73,7 L 74,7 L 74,8 L 74,9 L 74,10 L 74,11 L 73,11 L 73,12 L 73,13 L 73,14 L 73,15 L 73,16 L 73,17 L 73,18 L 72,18 L 72,19 L 72,20 L 73,20 L 74,20 L 75,20 L 75,21 L 76,21 L 76,22 L 76,23 L 76,24 L 75,24 L 75,25 L 76,25 L 76,26 L 76,27 L 76,28 L 75,28 L 74,28 L 73,28 L 72,28 L 71,28 L 70,28 L 69,28 L 68,28 L 67,28 L 66,28 L 65,28 Z', 'Milton Freewater': 'M 70,1 L 71,1 L 72,1 L 73,1 L 74,1 L 75,1 L 76,1 L 77,1 L 78,1 L 79,1 L 80,1 L 81,1 L 81,2 L 82,2 L 83,2 L 83,3 L 83,4 L 84,4 L 84,5 L 85,5 L 86,5 L 86,6 L 86,7 L 86,8 L 85,8 L 85,9 L 85,10 L 85,11 L 85,12 L 85,13 L 84,13 L 83,13 L 83,12 L 83,11 L 82,11 L 81,11 L 81,10 L 81,9 L 80,9 L 79,9 L 79,8 L 78,8 L 77,8 L 76,8 L 75,8 L 74,8 L 74,7 L 73,7 L 73,6 L 72,6 L 71,6 L 70,6 L 70,5 L 70,4 L 70,3 L 70,2 Z', 'Gold Beach': 'M 0,57 L 1,57 L 1,56 L 1,55 L 1,54 L 1,53 L 1,52 L 2,52 L 2,53 L 3,53 L 3,54 L 4,54 L 5,54 L 6,54 L 7,54 L 7,55 L 8,55 L 9,55 L 10,55 L 11,55 L 12,55 L 13,55 L 14,55 L 15,55 L 16,55 L 16,56 L 15,56 L 15,57 L 16,57 L 17,57 L 17,56 L 18,56 L 19,56 L 20,56 L 20,57 L 20,58 L 20,59 L 20,60 L 20,61 L 19,61 L 19,62 L 18,62 L 18,61 L 17,61 L 16,61 L 16,60 L 15,60 L 15,59 L 14,59 L 13,59 L 13,58 L 12,58 L 11,58 L 10,58 L 10,59 L 9,59 L 8,59 L 8,60 L 7,60 L 7,61 L 6,61 L 6,62 L 5,62 L 5,63 L 5,64 L 4,64 L 3,64 L 2,64 L 2,65 L 1,65 L 1,64 L 1,63 L 0,63 L 0,62 L 0,61 L 0,60 L 0,59 L 0,58 Z', 'Brookings': 'M 2,65 L 3,65 L 4,65 L 4,64 L 5,64 L 5,63 L 5,62 L 6,62 L 6,61 L 7,61 L 7,60 L 8,60 L 8,59 L 9,59 L 10,59 L 10,58 L 11,58 L 12,58 L 13,58 L 13,59 L 14,59 L 15,59 L 15,60 L 16,60 L 16,61 L 17,61 L 18,61 L 18,62 L 19,62 L 19,63 L 20,63 L 20,64 L 20,65 L 20,66 L 20,67 L 20,68 L 19,68 L 18,68 L 18,69 L 18,70 L 17,70 L 16,70 L 15,70 L 15,71 L 14,71 L 13,71 L 12,71 L 11,71 L 10,71 L 9,71 L 8,71 L 7,71 L 6,71 L 5,71 L 5,70 L 4,70 L 4,69 L 3,69 L 3,68 L 3,67 L 2,67 L 2,66 Z', 'Wallowa': 'M 83,2 L 84,2 L 85,2 L 86,2 L 87,2 L 88,2 L 89,2 L 89,3 L 90,3 L 90,4 L 91,4 L 91,3 L 92,3 L 93,3 L 93,4 L 93,5 L 94,5 L 94,6 L 94,7 L 94,8 L 94,9 L 93,9 L 93,10 L 93,11 L 93,12 L 92,12 L 92,13 L 92,14 L 92,15 L 92,16 L 91,16 L 91,17 L 91,18 L 91,19 L 90,19 L 90,20 L 89,20 L 88,20 L 87,20 L 86,20 L 86,21 L 85,21 L 85,22 L 84,22 L 84,21 L 84,20 L 85,20 L 85,19 L 84,19 L 84,18 L 84,17 L 84,16 L 84,15 L 84,14 L 84,13 L 85,13 L 85,12 L 85,11 L 85,10 L 85,9 L 85,8 L 86,8 L 86,7 L 86,6 L 86,5 L 85,5 L 84,5 L 84,4 L 83,4 L 83,3 Z', 'Baker City': 'M 67,31 L 68,31 L 68,30 L 68,29 L 68,28 L 69,28 L 70,28 L 71,28 L 72,28 L 73,28 L 74,28 L 75,28 L 75,29 L 76,29 L 77,29 L 78,29 L 78,28 L 78,27 L 79,27 L 79,28 L 80,28 L 80,29 L 80,30 L 80,31 L 81,31 L 82,31 L 83,31 L 84,31 L 85,31 L 85,30 L 86,30 L 86,29 L 87,29 L 88,29 L 89,29 L 90,29 L 90,30 L 91,30 L 91,31 L 92,31 L 92,32 L 92,33 L 92,34 L 91,34 L 91,35 L 91,36 L 90,36 L 89,36 L 89,37 L 88,37 L 87,37 L 87,36 L 86,36 L 85,36 L 85,35 L 84,35 L 83,35 L 82,35 L 82,36 L 81,36 L 80,36 L 79,36 L 79,37 L 78,37 L 77,37 L 77,38 L 76,38 L 75,38 L 75,39 L 74,39 L 74,40 L 74,41 L 74,42 L 73,42 L 72,42 L 72,41 L 72,40 L 71,40 L 70,40 L 70,39 L 70,38 L 69,38 L 69,37 L 69,36 L 69,35 L 68,35 L 68,34 L 68,33 L 68,32 L 67,32 Z', 'Medford': 'M 26,58 L 27,58 L 27,57 L 28,57 L 28,56 L 28,55 L 28,54 L 29,54 L 29,53 L 30,53 L 31,53 L 31,52 L 32,52 L 33,52 L 34,52 L 35,52 L 36,52 L 36,53 L 37,53 L 37,54 L 38,54 L 38,55 L 38,56 L 39,56 L 39,57 L 38,57 L 37,57 L 37,58 L 37,59 L 37,60 L 38,60 L 38,61 L 39,61 L 39,62 L 39,63 L 38,63 L 38,64 L 38,65 L 37,65 L 36,65 L 36,64 L 35,64 L 34,64 L 33,64 L 32,64 L 31,64 L 30,64 L 30,63 L 30,62 L 29,62 L 29,61 L 28,61 L 27,61 L 27,60 L 26,60 L 26,59 Z', 'Madras': 'M 35,30 L 36,30 L 36,29 L 36,28 L 36,27 L 37,27 L 37,26 L 38,26 L 38,25 L 38,24 L 38,23 L 39,23 L 40,23 L 41,23 L 41,24 L 42,24 L 42,23 L 43,23 L 43,22 L 44,22 L 45,22 L 45,23 L 45,24 L 46,24 L 47,24 L 48,24 L 49,24 L 50,24 L 51,24 L 52,24 L 53,24 L 53,25 L 54,25 L 54,26 L 53,26 L 53,27 L 53,28 L 54,28 L 54,29 L 54,30 L 54,31 L 53,31 L 52,31 L 51,31 L 50,31 L 50,32 L 49,32 L 48,32 L 48,33 L 47,33 L 46,33 L 46,34 L 45,34 L 44,34 L 43,34 L 42,34 L 41,34 L 40,34 L 39,34 L 38,34 L 37,34 L 36,34 L 36,33 L 35,33 L 35,32 L 35,31 Z', 'Grants Pass': 'M 15,70 L 16,70 L 17,70 L 18,70 L 18,69 L 18,68 L 19,68 L 20,68 L 20,67 L 20,66 L 20,65 L 20,64 L 20,63 L 21,63 L 22,63 L 22,62 L 23,62 L 24,62 L 24,61 L 25,61 L 25,60 L 26,60 L 27,60 L 27,61 L 28,61 L 29,61 L 29,62 L 30,62 L 30,63 L 30,64 L 31,64 L 31,65 L 31,66 L 31,67 L 31,68 L 30,68 L 30,69 L 30,70 L 30,71 L 29,71 L 28,71 L 27,71 L 26,71 L 25,71 L 24,71 L 23,71 L 22,71 L 21,71 L 20,71 L 19,71 L 18,71 L 17,71 L 16,71 L 15,71 Z', 'Ontario': 'M 69,43 L 70,43 L 70,42 L 70,41 L 70,40 L 71,40 L 72,40 L 72,41 L 72,42 L 73,42 L 74,42 L 74,41 L 74,40 L 74,39 L 75,39 L 75,38 L 76,38 L 77,38 L 77,37 L 78,37 L 79,37 L 79,36 L 80,36 L 81,36 L 82,36 L 82,35 L 83,35 L 84,35 L 85,35 L 85,36 L 86,36 L 87,36 L 87,37 L 88,37 L 88,38 L 87,38 L 87,39 L 87,40 L 88,40 L 88,41 L 88,42 L 88,43 L 88,44 L 88,45 L 88,46 L 88,47 L 88,48 L 87,48 L 87,49 L 86,49 L 85,49 L 85,50 L 85,51 L 84,51 L 83,51 L 83,52 L 82,52 L 81,52 L 80,52 L 80,51 L 80,50 L 79,50 L 78,50 L 78,51 L 78,52 L 77,52 L 77,51 L 76,51 L 76,50 L 75,50 L 74,50 L 73,50 L 72,50 L 72,49 L 72,48 L 72,47 L 72,46 L 71,46 L 71,45 L 70,45 L 70,44 L 69,44 Z', 'Bend': 'M 29,41 L 30,41 L 31,41 L 31,42 L 32,42 L 33,42 L 33,43 L 34,43 L 35,43 L 35,44 L 36,44 L 37,44 L 37,45 L 38,45 L 39,45 L 40,45 L 41,45 L 42,45 L 43,45 L 43,44 L 44,44 L 45,44 L 45,43 L 46,43 L 47,43 L 48,43 L 49,43 L 50,43 L 51,43 L 52,43 L 53,43 L 54,43 L 54,42 L 55,42 L 56,42 L 57,42 L 58,42 L 58,43 L 59,43 L 59,44 L 60,44 L 60,45 L 60,46 L 60,47 L 59,47 L 59,48 L 59,49 L 58,49 L 58,50 L 59,50 L 59,51 L 60,51 L 60,52 L 60,53 L 60,54 L 60,55 L 59,55 L 58,55 L 58,56 L 57,56 L 57,57 L 56,57 L 55,57 L 54,57 L 54,56 L 53,56 L 53,55 L 53,54 L 53,53 L 52,53 L 52,52 L 51,52 L 51,51 L 50,51 L 49,51 L 49,52 L 50,52 L 50,53 L 50,54 L 50,55 L 49,55 L 49,56 L 48,56 L 47,56 L 46,56 L 45,56 L 44,56 L 43,56 L 42,56 L 41,56 L 40,56 L 40,57 L 39,57 L 39,56 L 38,56 L 38,55 L 38,54 L 38,53 L 39,53 L 39,52 L 38,52 L 37,52 L 36,52 L 35,52 L 35,51 L 34,51 L 33,51 L 33,52 L 32,52 L 31,52 L 31,51 L 31,50 L 30,50 L 30,49 L 30,48 L 30,47 L 30,46 L 31,46 L 31,45 L 31,44 L 31,43 L 30,43 L 30,42 L 29,42 Z', 'Redmond': 'M 29,34 L 30,34 L 30,33 L 31,33 L 32,33 L 33,33 L 34,33 L 35,33 L 36,33 L 36,34 L 37,34 L 37,35 L 37,36 L 37,37 L 38,37 L 38,38 L 39,38 L 39,39 L 39,40 L 40,40 L 40,41 L 41,41 L 41,42 L 42,42 L 42,43 L 43,43 L 44,43 L 44,44 L 43,44 L 43,45 L 42,45 L 41,45 L 40,45 L 39,45 L 38,45 L 37,45 L 37,44 L 36,44 L 35,44 L 35,43 L 34,43 L 33,43 L 33,42 L 32,42 L 31,42 L 31,41 L 30,41 L 30,40 L 30,39 L 30,38 L 30,37 L 30,36 L 29,36 L 29,35 Z', 'Ashland': 'M 30,68 L 31,68 L 31,67 L 31,66 L 31,65 L 31,64 L 32,64 L 33,64 L 34,64 L 35,64 L 36,64 L 36,65 L 37,65 L 38,65 L 38,64 L 38,63 L 39,63 L 39,62 L 39,61 L 39,60 L 40,60 L 40,59 L 41,59 L 41,58 L 40,58 L 40,57 L 40,56 L 41,56 L 42,56 L 43,56 L 44,56 L 45,56 L 46,56 L 47,56 L 48,56 L 49,56 L 49,55 L 50,55 L 50,56 L 50,57 L 50,58 L 50,59 L 50,60 L 51,60 L 51,61 L 51,62 L 52,62 L 52,63 L 52,64 L 52,65 L 51,65 L 51,66 L 50,66 L 49,66 L 48,66 L 47,66 L 47,67 L 46,67 L 45,67 L 45,68 L 44,68 L 44,69 L 43,69 L 43,70 L 42,70 L 42,71 L 41,71 L 40,71 L 39,71 L 38,71 L 37,71 L 36,71 L 35,71 L 34,71 L 33,71 L 32,71 L 31,71 L 30,71 L 30,70 L 30,69 Z', 'Prineville': 'M 37,34 L 38,34 L 39,34 L 40,34 L 41,34 L 42,34 L 43,34 L 44,34 L 45,34 L 46,34 L 46,33 L 47,33 L 48,33 L 48,32 L 49,32 L 50,32 L 50,31 L 51,31 L 52,31 L 53,31 L 54,31 L 54,32 L 54,33 L 55,33 L 55,34 L 55,35 L 56,35 L 56,36 L 56,37 L 56,38 L 56,39 L 56,40 L 56,41 L 55,41 L 54,41 L 54,42 L 54,43 L 53,43 L 52,43 L 51,43 L 50,43 L 49,43 L 48,43 L 47,43 L 46,43 L 45,43 L 45,44 L 44,44 L 44,43 L 43,43 L 42,43 L 42,42 L 41,42 L 41,41 L 40,41 L 40,40 L 39,40 L 39,39 L 39,38 L 38,38 L 38,37 L 37,37 L 37,36 L 37,35 Z', 'Klamath Falls': 'M 42,70 L 43,70 L 43,69 L 44,69 L 44,68 L 45,68 L 45,67 L 46,67 L 47,67 L 48,67 L 48,66 L 49,66 L 50,66 L 51,66 L 52,66 L 52,65 L 53,65 L 53,64 L 54,64 L 54,63 L 54,62 L 53,62 L 53,61 L 53,60 L 52,60 L 52,59 L 52,58 L 52,57 L 52,56 L 53,56 L 54,56 L 54,57 L 55,57 L 56,57 L 57,57 L 57,58 L 58,58 L 58,59 L 59,59 L 59,60 L 59,61 L 59,62 L 59,63 L 59,64 L 59,65 L 59,66 L 59,67 L 58,67 L 58,68 L 58,69 L 58,70 L 59,70 L 59,71 L 58,71 L 57,71 L 56,71 L 55,71 L 54,71 L 53,71 L 52,71 L 51,71 L 50,71 L 49,71 L 48,71 L 47,71 L 46,71 L 45,71 L 44,71 L 43,71 L 42,71 Z', 'New Pine Creek': 'M 57,56 L 58,56 L 58,55 L 59,55 L 60,55 L 60,54 L 61,54 L 62,54 L 63,54 L 63,55 L 63,56 L 64,56 L 65,56 L 65,57 L 66,57 L 67,57 L 67,58 L 68,58 L 68,59 L 68,60 L 68,61 L 68,62 L 68,63 L 69,63 L 69,64 L 69,65 L 69,66 L 68,66 L 68,67 L 68,68 L 69,68 L 69,69 L 68,69 L 67,69 L 67,70 L 67,71 L 66,71 L 65,71 L 64,71 L 63,71 L 62,71 L 61,71 L 60,71 L 59,71 L 59,70 L 58,70 L 58,69 L 58,68 L 58,67 L 59,67 L 59,66 L 59,65 L 59,64 L 59,63 L 59,62 L 59,61 L 59,60 L 59,59 L 58,59 L 58,58 L 57,58 L 57,57 Z', 'John Day': 'M 54,41 L 55,41 L 56,41 L 56,40 L 56,39 L 56,38 L 56,37 L 56,36 L 56,35 L 55,35 L 55,34 L 55,33 L 56,33 L 57,33 L 58,33 L 58,32 L 58,31 L 58,30 L 58,29 L 59,29 L 59,28 L 59,27 L 60,27 L 60,26 L 61,26 L 62,26 L 63,26 L 63,27 L 64,27 L 65,27 L 65,28 L 66,28 L 67,28 L 68,28 L 68,29 L 68,30 L 68,31 L 67,31 L 67,32 L 68,32 L 68,33 L 68,34 L 68,35 L 69,35 L 69,36 L 69,37 L 69,38 L 70,38 L 70,39 L 70,40 L 70,41 L 70,42 L 70,43 L 69,43 L 69,44 L 68,44 L 67,44 L 67,45 L 66,45 L 65,45 L 65,44 L 64,44 L 63,44 L 62,44 L 62,45 L 61,45 L 60,45 L 60,44 L 59,44 L 59,43 L 58,43 L 58,42 L 57,42 L 56,42 L 55,42 L 54,42 Z', 'Jordan Valley': 'M 78,56 L 79,56 L 79,55 L 79,54 L 80,54 L 80,53 L 80,52 L 81,52 L 82,52 L 83,52 L 83,51 L 84,51 L 85,51 L 85,50 L 85,49 L 86,49 L 87,49 L 87,48 L 88,48 L 88,49 L 89,49 L 89,50 L 89,51 L 89,52 L 89,53 L 89,54 L 89,55 L 89,56 L 89,57 L 89,58 L 89,59 L 89,60 L 89,61 L 89,62 L 89,63 L 88,63 L 87,63 L 86,63 L 85,63 L 84,63 L 84,64 L 83,64 L 83,63 L 82,63 L 81,63 L 81,62 L 80,62 L 79,62 L 79,61 L 79,60 L 78,60 L 78,59 L 78,58 L 78,57 Z', 'Burns': 'M 58,49 L 59,49 L 59,48 L 59,47 L 60,47 L 60,46 L 60,45 L 61,45 L 62,45 L 62,44 L 63,44 L 64,44 L 65,44 L 65,45 L 66,45 L 67,45 L 67,44 L 68,44 L 69,44 L 70,44 L 70,45 L 71,45 L 71,46 L 72,46 L 72,47 L 72,48 L 72,49 L 72,50 L 71,50 L 71,51 L 70,51 L 70,52 L 69,52 L 69,53 L 69,54 L 68,54 L 68,55 L 68,56 L 68,57 L 68,58 L 67,58 L 67,57 L 66,57 L 65,57 L 65,56 L 64,56 L 63,56 L 63,55 L 63,54 L 62,54 L 61,54 L 61,53 L 60,53 L 60,52 L 60,51 L 59,51 L 59,50 L 58,50 Z', 'Fields': 'M 67,69 L 68,69 L 69,69 L 69,68 L 68,68 L 68,67 L 68,66 L 69,66 L 69,65 L 69,64 L 69,63 L 68,63 L 68,62 L 68,61 L 68,60 L 68,59 L 68,58 L 68,57 L 68,56 L 68,55 L 68,54 L 69,54 L 69,53 L 69,52 L 70,52 L 70,51 L 71,51 L 71,50 L 72,50 L 73,50 L 74,50 L 75,50 L 76,50 L 76,51 L 77,51 L 77,52 L 78,52 L 78,51 L 78,50 L 79,50 L 80,50 L 80,51 L 80,52 L 80,53 L 80,54 L 79,54 L 79,55 L 79,56 L 78,56 L 78,57 L 78,58 L 78,59 L 78,60 L 79,60 L 79,61 L 79,62 L 80,62 L 81,62 L 81,63 L 82,63 L 83,63 L 83,64 L 84,64 L 84,63 L 85,63 L 86,63 L 87,63 L 88,63 L 89,63 L 89,64 L 89,65 L 89,66 L 89,67 L 89,68 L 89,69 L 89,70 L 89,71 L 88,71 L 87,71 L 86,71 L 85,71 L 84,71 L 83,71 L 82,71 L 81,71 L 80,71 L 79,71 L 78,71 L 77,71 L 76,71 L 75,71 L 74,71 L 73,71 L 72,71 L 71,71 L 70,71 L 69,71 L 68,71 L 67,71 L 67,70 Z'}
SVG_CITY_ID = {}
SVG_RESULT_KEY = {}
# Requested map colors: eight distinct Representative race classifications.
# These colors affect ONLY the map display; they do not change any election logic,
# candidate selection, calculations, or stored election data.
SVG_VERY_CLOSE_RED = "#f6b6b6"
SVG_LEAN_RED = "#ee8888"
SVG_LIKELY_RED = "#df5555"
SVG_SOLID_RED = "#b71c1c"
SVG_VERY_CLOSE_BLUE = "#b9d8f0"
SVG_LEAN_BLUE = "#83b8e3"
SVG_LIKELY_BLUE = "#4d91d1"
SVG_SOLID_BLUE = "#1559a6"
SVG_NEUTRAL = "#bdbdbd"
SVG_CITY_BORDER = "#333333"
SVG_CITY_BORDER_WIDTH = 0.10
def get_svg_map_color(result):
    """Return the display color for a Representative race result."""
    winner = result.get("party") or result.get("winner_party")
    margin = abs(float(result.get("margin", 0) or 0))
    if winner == "Republican":
        if margin < 2.5:
            return SVG_VERY_CLOSE_RED
        if margin < 7.5:
            return SVG_LEAN_RED
        if margin < 15:
            return SVG_LIKELY_RED
        return SVG_SOLID_RED
    if winner == "Democrat":
        if margin < 2.5:
            return SVG_VERY_CLOSE_BLUE
        if margin < 7.5:
            return SVG_LEAN_BLUE
        if margin < 15:
            return SVG_LIKELY_BLUE
        return SVG_SOLID_BLUE
    return SVG_NEUTRAL
def get_svg_map_classification(result):
    """Return the exact display classification used by the map legend."""
    winner = result.get("party") or result.get("winner_party")
    margin = abs(float(result.get("margin", 0) or 0))
    if winner == "Republican":
        if margin < 2.5:
            return "Very Close Red"
        if margin < 7.5:
            return "Lean Red"
        if margin < 15:
            return "Likely Red"
        return "Solid Red"
    if winner == "Democrat":
        if margin < 2.5:
            return "Very Close Blue"
        if margin < 7.5:
            return "Lean Blue"
        if margin < 15:
            return "Likely Blue"
        return "Solid Blue"
    return "Tie"
def draw_map(map_results, environment_name):
    """Generate an SVG containing the Oregon city map and representative results only."""
    output_file = "oregon_election_map_" + str(current_year) + ".svg"
    scale = 7.0
    width = 1800
    height = int(85 + SVG_VIEW_H * scale + 40)
    svg_parts = []
    svg_parts.append('<?xml version="1.0" encoding="UTF-8"?>')
    svg_parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
    )
    svg_parts.append('<title>Republic of Oregon Representative Election Map</title>')
    svg_parts.append(f'<rect width="{width}" height="{height}" fill="white"/>')
    svg_parts.append(
        '<text x="30" y="38" font-family="Arial" font-size="24" '
        'font-weight="bold">REPUBLIC OF OREGON</text>'
    )
    svg_parts.append(
        '<text x="30" y="62" font-family="Arial" font-size="14">'
        'Representative Election Map \u2014 ' + str(current_year) + ' | ' +
        str(environment_name) + '</text>'
    )
    svg_parts.append(
        f'<g transform="translate(30,85) scale({scale})" shape-rendering="crispEdges">'
    )
    for city, path_data in CITY_SVG_PATHS.items():
        result_key = SVG_RESULT_KEY.get(city, city)
        result = map_results.get(
            result_key,
            {"party": "Tie", "previous_party": None, "margin": 0}
        )
        color = get_svg_map_color(result)
        classification = get_svg_map_classification(result)
        svg_id = SVG_CITY_ID.get(city, city)
        safe_city = html.escape(city, quote=True)
        safe_classification = html.escape(classification, quote=True)
        svg_parts.append(
            f'<path id="{html.escape(svg_id, quote=True)}" d="{path_data}" '
            f'fill="{color}" stroke="{SVG_CITY_BORDER}" '
            f'stroke-width="{SVG_CITY_BORDER_WIDTH}" stroke-linejoin="miter">'
            f'<title>{safe_city} \u2014 {safe_classification}</title></path>'
        )
    svg_parts.append('</g>')
    panel_x = int(30 + SVG_VIEW_W * scale + 40)
    svg_parts.append('<g font-family="Arial" font-size="13">')
    svg_parts.append(
        f'<text x="{panel_x}" y="35" font-size="20" font-weight="bold">'
        'REPRESENTATIVE RESULTS</text>'
    )
    legend = [
        (SVG_VERY_CLOSE_RED, "Very Close Red"),
        (SVG_LEAN_RED, "Lean Red"),
        (SVG_LIKELY_RED, "Likely Red"),
        (SVG_SOLID_RED, "Solid Red"),
        (SVG_VERY_CLOSE_BLUE, "Very Close Blue"),
        (SVG_LEAN_BLUE, "Lean Blue"),
        (SVG_LIKELY_BLUE, "Likely Blue"),
        (SVG_SOLID_BLUE, "Solid Blue"),
    ]
    for i, (color, label) in enumerate(legend):
        col = i % 3
        row = i // 3
        x = panel_x + col * 250
        y = 62 + row * 28
        svg_parts.append(
            f'<rect x="{x}" y="{y - 12}" width="18" height="18" '
            f'fill="{color}" stroke="{SVG_CITY_BORDER}" stroke-width="0.5"/>'
        )
        svg_parts.append(f'<text x="{x + 26}" y="{y + 3}">{label}</text>')
    svg_parts.append(
        f'<text x="{panel_x}" y="150" font-size="18" font-weight="bold">'
        'CITY WINNERS</text>'
    )
    cities = list(CITY_SVG_PATHS)
    city_col_width = 335
    city_y0 = 176
    city_row_height = 44
    for i, city in enumerate(cities):
        col = i % 3
        row = i // 3
        x = panel_x + col * city_col_width
        y = city_y0 + row * city_row_height
        result_key = SVG_RESULT_KEY.get(city, city)
        result = map_results.get(
            result_key,
            {"party": "Tie", "previous_party": None, "margin": 0}
        )
        classification = get_svg_map_classification(result)
        color = get_svg_map_color(result)
        svg_parts.append(
            f'<rect x="{x}" y="{y - 10}" width="12" height="12" '
            f'fill="{color}" stroke="{SVG_CITY_BORDER}" stroke-width="0.5"/>'
        )
        svg_parts.append(
            f'<text x="{x + 17}" y="{y}" font-size="12" '
            f'textLength="245" lengthAdjust="spacingAndGlyphs">'
            f'{html.escape(city, quote=True)}: '
            f'{html.escape(classification, quote=True)}</text>'
        )
    svg_parts.append('</g>')
    svg_parts.append('</svg>')
    with open(output_file, "w", encoding="utf-8") as file_object:
        file_object.write("\n".join(svg_parts))
    try:
        import webbrowser
        webbrowser.open(Path(output_file).resolve().as_uri())
    except Exception:
        pass
    print("SVG election map written to:", output_file)
def refresh_all_politician_ages(year=None):
    """Refresh every politician's age from their permanent birth year."""
    if year is None:
        year = current_year
    for person in history.get("politicians", {}).values():
        ensure_birth_year(person, year)
        refresh_person_age(person, year)
    for office, key, person in all_officeholders():
        ensure_birth_year(person, year)
        refresh_person_age(person, year)
    for key in ("president", "vice_president"):
        person = history.get(key)
        if isinstance(person, dict):
            ensure_birth_year(person, year)
            refresh_person_age(person, year)
PROPERTY_OPTIONS = {"skip": True, "maps_dir": None, "regenerate": False}
def run_property_update(history_file):
    """The Oregon world has no baked property registry yet, so there is nothing to update."""
    return
history = None
current_year = STARTING_YEAR
def main(mode=None):
 global CANDIDATES_USED_THIS_YEAR, history, current_year, HISTORY_FILE
 if mode is None:
     parser = argparse.ArgumentParser(
         description="Republic of Oregon election simulator"
     )
     parser.add_argument(
         "--mode",
         choices=("ideology-only", "ideology-and-elections"),
         default="ideology-and-elections",
         help="Update ideology only, or update ideology and run the next election cycle.",
     )
     parser.add_argument(
         "--history-file",
         default=HISTORY_FILE,
         help="Path to Oregon.json.",
     )
     parser.add_argument(
         "--no-property-update",
         action="store_true",
         help="Skip the wealth / birthplace / housing (unoccupied-home assignment) / city-map update that normally runs after each election cycle.",
     )
     parser.add_argument(
         "--maps-dir",
         default=None,
         help="Folder for the per-city SVG address maps (omit to skip drawing maps).",
     )
     args = parser.parse_args()
     mode = args.mode
     HISTORY_FILE = args.history_file
     PROPERTY_OPTIONS["skip"] = args.no_property_update
     PROPERTY_OPTIONS["maps_dir"] = args.maps_dir
     PROPERTY_OPTIONS["regenerate"] = False      # buildings are sealed: regenerating them is disabled
 if mode == "property-update":
     PROPERTY_OPTIONS["skip"] = False
     run_property_update(HISTORY_FILE)
     print("Property update only: no elections were run.")
     return
 history = load_history()
 current_year = int(history.get("year", STARTING_YEAR))
 ensure_ideology_data(history)
 if mode == "ideology-only":
     save_history(history, age_reference_year=current_year)
     print(f"Ideology data updated for {len(history.get('politicians', {}))} politicians; no elections were run.")
     print(f"Saved: {HISTORY_FILE}")
     return
 # Completely reset yearly candidate reservations.
 CANDIDATES_USED_THIS_YEAR = set()
 # Apply mortality before candidates are selected.
 process_retired_politician_deaths(current_year)
 # Remove legacy/deceased people from active offices.
 for name, person in list(history.get("politicians", {}).items()):
     if politician_is_dead(person, current_year):
         remove_person_from_all_offices(name)
         person["retired"] = True
         person["career_status"] = "Deceased"
 # Age is always derived from permanent birth year for the current simulation year.
 refresh_all_politician_ages(current_year)
 (
     environment_name,
     base_environment
 ) = random.choice(
     ENVIRONMENTS
 )
 environment_strength = (
     base_environment +
     random.uniform(
         -2.0,
         2.0
     )
 )
 print(
     "\n" +
     "=" * 60
 )
 print(
     "REPUBLIC OF OREGON ELECTION"
 )
 print(
     "=" * 60
 )
 print(
     "ELECTION YEAR:",
     current_year
 )
 print(
     "WORLD ENVIRONMENT:",
     environment_name
 )
 print(
     "ENVIRONMENT STRENGTH:",
     round(
         environment_strength,
         2
     )
 )
 print()
 map_results = {}
 # Results retained for the SVG statewide panels.
 svg_governor_results = []
 svg_senate_results = []
 # Results retained for the SVG statewide panels.
 svg_governor_results = []
 svg_senate_results = []
 representative_counts = {
     "Democrat": 0,
     "Republican": 0,
     "Tie": 0
 }
 senate_counts = {
     "Democrat": 0,
     "Republican": 0
 }
 # ========================================================
 # PRESIDENT
 #
 # Run first so a politician recruited nationally cannot
 # later appear in another race.
 # ========================================================
 if current_year % 4 == 0:
     print(
         "=" * 60
     )
     print(
         "NATIONAL PRESIDENTIAL ELECTION"
     )
     print(
         "=" * 60
     )
     presidential = (
         simulate_president(
             environment_strength
         )
     )
     print_race(
         "PRESIDENT OF THE REPUBLIC",
         presidential
     )
 else:
     print(
         "No presidential election this year."
     )
     if history.get(
         "president"
     ):
         p = history[
             "president"
         ]
         p["approval"] = (
             approval_rating(
                 p,
                 environment_strength
             )
         )
         print(
             "Current President:",
             p["name"],
             "(" +
             p["party"] +
             ")",
             "| approval",
             round(
                 p[
                     "approval"
                 ],
                 1
             ),
             "%"
         )
 # ========================================================
 # GOVERNOR SCHEDULE
 # ========================================================
 governor_year = globals().get("governor_election_year", lambda year: year % 4 != 0)(current_year)
 # ========================================================
 # SENATE REGULAR SCHEDULE
 # ========================================================
 senate_class = (
     (
         current_year -
         STARTING_YEAR
     )
     // 2
 ) % 3
 senate_this_year = (
     SENATE_SCHEDULE[
         senate_class
     ]
 )
 # ========================================================
 # STATES
 # ========================================================
 for state, cities in CITY_POPULATIONS.items():
     print(
         "\n" +
         "#" * 60
     )
     print(
         state.upper()
     )
     print(
         "#" * 60
     )
     # ----------------------------------------------------
     # GOVERNOR
     # ----------------------------------------------------
     if governor_year:
         governor = (
             simulate_governor(
                 state,
                 environment_strength
             )
         )
         svg_governor_results.append({
             "state": state,
             "result": governor
         })
         print_race(
             "GOVERNOR ELECTION",
             governor
         )
     else:
         governor = history[
             "governors"
         ].get(
             state
         )
         if governor:
             governor[
                 "approval"
             ] = approval_rating(
                 governor,
                 environment_strength
             )
             print(
                 "Governor:",
                 governor[
                     "name"
                 ],
                 "(" +
                 governor[
                     "party"
                 ] +
                 ")",
                 "| next election",
                 governor[
                     "next_election"
                 ],
                 "| approval",
                 round(
                     governor[
                         "approval"
                     ],
                     1
                 ),
                 "%"
             )
     # ----------------------------------------------------
     # SPECIAL SENATE ELECTIONS
     # ----------------------------------------------------
     special_keys = list(
         history[
             "special_senate_elections"
         ].keys()
     )
     for special_key in special_keys:
         special = history[
             "special_senate_elections"
         ][special_key]
         if special[
             "state"
         ] == state:
             print(
                 "\nSPECIAL SENATE ELECTION"
             )
             senate = (
                 simulate_senator(
                     state,
                     special[
                         "seat"
                     ],
                     environment_strength,
                     special[
                         "term_end"
                     ]
                 )
             )
             svg_senate_results.append({
                 "state": state,
                 "seat": special["seat"],
                 "result": senate
             })
             print_race(
                 "SPECIAL SENATE ELECTION - SEAT " +
                 str(
                     special[
                         "seat"
                     ]
                 ),
                 senate
             )
     # ----------------------------------------------------
     # REGULAR SENATE ELECTIONS
     # ----------------------------------------------------
     for scheduled_state, seat in senate_this_year:
         if scheduled_state == state:
             key = senate_key(
                 state,
                 seat
             )
             # Don't run two elections for the same seat.
             if (
                 key
                 in
                 history[
                     "special_senate_elections"
                 ]
             ):
                 continue
             senate = (
                 simulate_senator(
                     state,
                     seat,
                     environment_strength
                 )
             )
             svg_senate_results.append({
                 "state": state,
                 "seat": seat,
                 "result": senate
             })
             print_race(
                 "SENATE ELECTION - SEAT " +
                 str(seat),
                 senate
             )
     # ----------------------------------------------------
     # REPRESENTATIVES
     # ----------------------------------------------------
     print(
         "\nREPRESENTATIVE ELECTIONS"
     )
     for city in cities:
         result = (
             simulate_representative(
                 city,
                 environment_strength
             )
         )
         representative_counts[
             result[
                 "winner_party"
             ]
         ] += 1
         print_race(
             city +
             " REPRESENTATIVE",
             result
         )
         print(
             "Registered Democratic base:",
             result[
                 "original_democratic"
             ]
         )
         print(
             "Registered Republican base:",
             result[
                 "original_republican"
             ]
         )
         print(
             "Independent / movable voters:",
             result[
                 "original_independent"
             ]
         )
         print(
             "Next representative election:",
             current_year + 2
         )
         map_results[city] = {
             "party":
                 result[
                     "winner_party"
                 ],
             "margin":
                 result[
                     "margin"
                 ],
             "previous_party":
                 result.get(
                     "previous_party"
                 )
         }
 # ========================================================
 # COUNT SENATE
 # ========================================================
 for senator in history[
     "senators"
 ].values():
     senate_counts[
         senator[
             "party"
         ]
     ] += 1
 # ========================================================
 # CURRENT GOVERNMENT
 # ========================================================
 print(
     "\n" +
     "=" * 60
 )
 print(
     "CURRENT GOVERNMENT"
 )
 print(
     "=" * 60
 )
 # President.
 if history.get(
     "president"
 ):
     p = history[
         "president"
     ]
     print(
         "President:",
         p[
             "name"
         ],
         "(" +
         p[
             "party"
         ] +
         ")",
         "| terms:",
         p[
             "terms"
         ],
         "| last election:",
         p.get(
             "last_elected"
         ),
         str(
             round(
                 p.get(
                     "last_election_percent",
                     0
                 ),
                 1
             )
         ) + "%",
         "| next:",
         p[
             "next_election"
         ]
     )
 else:
     print(
         "President: Vacant"
     )
 # Vice President.
 if history.get("vice_president"):
     vp = history["vice_president"]
     print(
         "Vice President:",
         vp["name"],
         "(" + vp["party"] + ")",
         "| terms:",
         vp.get("terms", 1),
         "| elected:",
         vp.get("last_elected"),
         "| next:",
         vp.get("next_election")
     )
 else:
     print("Vice President: Vacant")
 # Representatives.
 print(
     "\nREPRESENTATIVES"
 )
 print(
     "Democratic:",
     representative_counts[
         "Democrat"
     ]
 )
 print(
     "Republican:",
     representative_counts[
         "Republican"
     ]
 )
 print(
     "Ties:",
     representative_counts[
         "Tie"
     ]
 )
 # Senate.
 print(
     "\nSENATE"
 )
 print(
     "Democratic seats:",
     senate_counts[
         "Democrat"
     ]
 )
 print(
     "Republican seats:",
     senate_counts[
         "Republican"
     ]
 )
 print(
     "Vacant seats:",
     12 -
     senate_counts[
         "Democrat"
     ] -
     senate_counts[
         "Republican"
     ]
 )
 # ========================================================
 # COMPLETE OFFICEHOLDER + ELECTION HISTORY
 # ========================================================
 print_complete_history()
 # ========================================================
 # SAVE ELECTION HISTORY
 # ========================================================
 history[
     "past_elections"
 ].append({
     "year":
         current_year,
     "environment":
         environment_name,
     "environment_strength":
         environment_strength,
     "governor_elections_held":
         governor_year,
     "senate_class":
         senate_class,
     "presidential_election_held":
         current_year % 4 == 0
 })
 history[
     "year"
 ] = (
     current_year +
     2
 )
 save_history(
     history,
     age_reference_year=current_year
 )
 # ========================================================
 # WEALTH / BIRTHPLACE / HOUSING / CITY MAPS (adds data only)
 # ========================================================
 try:
     run_property_update(HISTORY_FILE)
 except Exception as property_error:
     print("Property update failed (election results were already saved):", property_error)
 # ========================================================
 # DRAW MAP
 # ========================================================
 draw_map(map_results, environment_name)
# ============================================================
# PROGRAM ENTRY POINT
# ============================================================
if __name__ == "__main__":
 main()

CITY_CULTURE_WEIGHTS = {}
CULTURAL_NAME_POOLS = {}
