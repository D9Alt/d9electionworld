# Republic of Alaska election simulator - generated from the NorCal simulator system for the Alaska WorldBox world.
import random
import json
import argparse
import os
import tempfile
# Embedded religion data and city-weighted assignment logic.
# ============================================================
# REPUBLIC OF ALASKA - ALASKA WORLDBOX WORLD
# Built from the user's Alaska WorldBox map (map.wbox): 42 cities, 7 kingdoms
# (kingdoms act as the republic's "states"), populations = living citizens.
# ============================================================
# Religious makeup of every city, as raw head-counts that sum to the city's
# population.  Tradition shares follow Pew Religious Landscape / PRRI-style
# Alaska profiles for each city's community type (Rio Grande Valley and border
# towns heavily Catholic, East Alaska / Panhandle Baptist and non-denominational,
# metro areas and college towns with large unaffiliated shares).
# city, state, population, [Baptist, Catholic, Methodist, Non-denominational, Other Faith, Unaffiliated], attendance percent
RELIGION_ROWS = [('St. Michael', 'Kodiak', 698, [70, 174, 70, 105, 70, 209], 35), ('Nome', 'Yukon', 1613, [161, 403, 161, 242, 161, 485], 35), ('Bethel', 'Kodiak', 618, [62, 154, 62, 93, 62, 185], 35), ('Ketchikan', 'Tongass', 100, [10, 25, 10, 15, 10, 30], 35), ('Utqiagvik', 'Barrow', 775, [78, 194, 78, 116, 78, 231], 35), ('Sitka', 'Tongass', 104, [10, 26, 10, 16, 10, 32], 35), ('Juneau', 'Tongass', 44, [4, 11, 4, 7, 4, 14], 35), ('Bettles', 'Barrow', 273, [27, 68, 27, 41, 27, 83], 35), ('Noatak', 'Barrow', 254, [25, 64, 25, 38, 25, 77], 35), ('Tok', 'Klondike', 287, [29, 72, 29, 43, 29, 85], 35), ('Whittier', 'Klondike', 39, [4, 10, 4, 6, 4, 11], 35), ('Dillingham', 'Kodiak', 622, [62, 156, 62, 93, 62, 187], 35), ('Candle', 'Yukon', 694, [69, 174, 69, 104, 69, 209], 35), ('Kobuk', 'Barrow', 357, [36, 89, 36, 54, 36, 106], 35), ('Cape Espenberg', 'Yukon', 287, [29, 72, 29, 43, 29, 85], 35), ('Delta Junction', 'Klondike', 530, [53, 132, 53, 80, 53, 159], 35), ('York', 'Yukon', 252, [25, 63, 25, 38, 25, 76], 35), ('Galena', 'Yukon', 203, [20, 51, 20, 30, 20, 62], 35), ('Wasilla', 'Klondike', 492, [49, 123, 49, 74, 49, 148], 35), ('Fort Yukon', 'Barrow', 966, [97, 242, 97, 145, 97, 288], 35), ('Talkeetna', 'Klondike', 554, [55, 138, 55, 83, 55, 168], 35), ('Lake Minchumina', 'Kodiak', 346, [35, 86, 35, 52, 35, 103], 35), ('Prudhoe Bay', 'Barrow', 198, [20, 50, 20, 30, 20, 58], 35), ('Anchorage', 'Klondike', 664, [66, 166, 66, 100, 66, 200], 35), ('Lime Village', 'Kodiak', 710, [71, 178, 71, 106, 71, 213], 35), ('Willow', 'Klondike', 325, [32, 81, 32, 49, 32, 99], 35), ('Tanana', 'Yukon', 661, [66, 165, 66, 99, 66, 199], 35), ('Gordon', 'Barrow', 141, [14, 35, 14, 21, 14, 43], 35), ('Fairbanks', 'Klondike', 1721, [172, 430, 172, 258, 172, 517], 35), ('Port Heiden', 'Kodiak', 549, [55, 137, 55, 82, 55, 165], 35), ('Kodiak', 'Kodiak', 254, [25, 64, 25, 38, 25, 77], 35), ('Cold Bay', 'Kodiak', 786, [79, 196, 79, 118, 79, 235], 35), ('Gambell', 'Yukon', 339, [34, 85, 34, 51, 34, 101], 35)]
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
# City PVI reference (Alaska):
# - Each value is the city's Republican share of the two-party vote on a 0-100
#   rightward scale, built from the 2024 presidential returns of the real
#   county each city sits in (Alaska Secretary of State / AP county margins),
#   adjusted toward the city's own partisanship where the city differs sharply
#   from its county (e.g. Houston vs Harris County, College Station vs Brazos).
# - There is no Weaverville-style hub city in Alaska: the hub boost is disabled.
#
CITY_PVI_REFERENCE = {'St. Michael': 40, 'Nome': 48, 'Bethel': 35, 'Ketchikan': 55, 'Utqiagvik': 40, 'Sitka': 45, 'Juneau': 35, 'Bettles': 60, 'Noatak': 40, 'Tok': 70, 'Whittier': 50, 'Dillingham': 45, 'Candle': 55, 'Kobuk': 40, 'Cape Espenberg': 45, 'Delta Junction': 75, 'York': 55, 'Galena': 45, 'Wasilla': 70, 'Fort Yukon': 40, 'Talkeetna': 50, 'Lake Minchumina': 65, 'Prudhoe Bay': 75, 'Anchorage': 50, 'Lime Village': 40, 'Willow': 70, 'Tanana': 45, 'Gordon': 50, 'Fairbanks': 55, 'Port Heiden': 45, 'Kodiak': 55, 'Cold Bay': 60, 'Gambell': 35}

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
WEAVERVILLE_HUB_CITY = "__no_hub_city__"  # Alaska has no hub city; boost disabled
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
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Alaska.json")
STARTING_YEAR = 2026
RETIREMENT_DEATH_START_AGE = 80
RETIREMENT_DEATH_CERTAIN_AGE = 110
RETIREMENT_DEATH_MAX_PROBABILITY = 0.99
# ============================================================
# REPUBLIC OF ALASKA
# FIXED CITY POPULATIONS AND VOTER REGISTRATION BASELINES
# ============================================================
# Voter registration baselines.  Alaska does NOT register voters by party, so each
# city's Republican / Democratic / independent counts are modeled from real data:
#   * two-party lean  = 2024 presidential result of the city's real county
#                       (Alaska SOS / AP margins), adjusted for city-vs-county gaps;
#   * independents    = movable voters, larger in swing-leaning cities, college
#                       towns and big metros, smaller in lopsided cities.
# Every city's three counts sum exactly to its WorldBox population.
CITY_DATA = {'Kodiak': {'St. Michael': {'population': 698, 'independents': 168}, 'Bethel': {'population': 618, 'independents': 148}, 'Dillingham': {'population': 622, 'independents': 149}, 'Lake Minchumina': {'population': 346, 'independents': 83}, 'Lime Village': {'population': 710, 'independents': 170}, 'Port Heiden': {'population': 549, 'independents': 132}, 'Kodiak': {'population': 254, 'independents': 61}, 'Cold Bay': {'population': 786, 'independents': 189}}, 'Yukon': {'Nome': {'population': 1613, 'independents': 387}, 'Candle': {'population': 694, 'independents': 167}, 'Cape Espenberg': {'population': 287, 'independents': 69}, 'York': {'population': 252, 'independents': 60}, 'Galena': {'population': 203, 'independents': 49}, 'Tanana': {'population': 661, 'independents': 159}, 'Gambell': {'population': 339, 'independents': 81}}, 'Tongass': {'Ketchikan': {'population': 100, 'independents': 24}, 'Sitka': {'population': 104, 'independents': 25}, 'Juneau': {'population': 44, 'independents': 11}}, 'Barrow': {'Utqiagvik': {'population': 775, 'independents': 186}, 'Bettles': {'population': 273, 'independents': 66}, 'Noatak': {'population': 254, 'independents': 61}, 'Kobuk': {'population': 357, 'independents': 86}, 'Fort Yukon': {'population': 966, 'independents': 232}, 'Prudhoe Bay': {'population': 198, 'independents': 48}, 'Gordon': {'population': 141, 'independents': 34}}, 'Klondike': {'Tok': {'population': 287, 'independents': 69}, 'Whittier': {'population': 39, 'independents': 9}, 'Delta Junction': {'population': 530, 'independents': 127}, 'Wasilla': {'population': 492, 'independents': 118}, 'Talkeetna': {'population': 554, 'independents': 133}, 'Anchorage': {'population': 664, 'independents': 159}, 'Willow': {'population': 325, 'independents': 78}, 'Fairbanks': {'population': 1721, 'independents': 413}}}

# Registration is a simulation estimate, not an official Alaska party roll.
# Use the same enrollment assumption in every city, without religion or party
# affecting eligibility. Preserve each city's target two-party lean after the
# neutral independent split, rather than silently pulling every city to 50/50.
MODELED_ENROLLMENT_RATE = 0.646
REGISTRATION_MODEL = {'version': 2, 'official_party_registration': False, 'state_has_party_registration': True, 'modeled_enrollment_rate': 0.646, 'assumed_adult_share': 0.76, 'assumed_adult_enrollment': 0.85, 'reference_party_shares': {'Democrat': 0.1231, 'Republican': 0.2396, 'Other': 0.6373}, 'sources': [{'date': '2024-10-03', 'url': 'https://ballot-access.org/2024/10/03/new-alaska-registration-data-6/', 'note': 'Secondary report of Alaska Elections registration tally; Other combines nonpartisan, undeclared and minor-party voters.'}], 'method': 'Dated statewide registration shares calibrated to the saved world population; local affiliation is a smoothed game estimate, not official city records. Adult share and adult enrollment are assumptions. Voting preference is modeled separately.', 'other_definition': 'Unaffiliated and minor-party registrations combined; not all are Independent Party members.', 'election_method': 'Separate city voting-preference buckets preserve local partisan lean with neutral independents; affiliation is not treated as a guaranteed vote.'}
REGISTRATION_REPUBLICAN_SHARES = {'St. Michael': 0.6005173769300909, 'Bethel': 0.5667978277480872, 'Dillingham': 0.6319840040251774, 'Lake Minchumina': 0.7452712735678761, 'Lime Village': 0.6005173769300909, 'Port Heiden': 0.6319840040251774, 'Kodiak': 0.6903186812776932, 'Cold Bay': 0.718033094211964, 'Nome': 0.6500242654099013, 'Candle': 0.6903186812776932, 'Cape Espenberg': 0.6319840040251774, 'York': 0.6903186812776932, 'Galena': 0.6319840040251774, 'Tanana': 0.6319840040251774, 'Gambell': 0.5667978277480872, 'Ketchikan': 0.6903186812776932, 'Sitka': 0.6319840040251774, 'Juneau': 0.5667978277480872, 'Utqiagvik': 0.6005173769300909, 'Bettles': 0.718033094211964, 'Noatak': 0.6005173769300909, 'Kobuk': 0.6005173769300909, 'Fort Yukon': 0.6005173769300909, 'Prudhoe Bay': 0.7998363110319727, 'Gordon': 0.6617659050402585, 'Tok': 0.7724007721387984, 'Whittier': 0.6617659050402585, 'Delta Junction': 0.7998363110319727, 'Wasilla': 0.7724007721387984, 'Talkeetna': 0.6617659050402585, 'Anchorage': 0.6617659050402585, 'Willow': 0.7724007721387984, 'Fairbanks': 0.6903186812776932}
REGISTRATION_OTHER_SHARE = 0.6373
def modeled_city_registration(data, republican_share, affiliation_share=None):
    population = data["population"]
    registered = round(population * MODELED_ENROLLMENT_RATE)
    other = round(registered * REGISTRATION_OTHER_SHARE)
    republican = round((registered-other) * (affiliation_share if affiliation_share is not None else 0.6606010476978219))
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
# ALASKA NAME POOLS (Hispanic share of each city follows Census figures)
# ------------------------------------------------------------
HISPANIC_MALE_NAMES = ["Jose","Juan","Luis","Carlos","Miguel","Jesus","Manuel","Ricardo","Roberto","Alejandro","Javier","Fernando","Eduardo","Mario","Raul","Rafael","Sergio","Armando","Hector","Ernesto","Gilberto","Rolando","Arturo","Oscar","Pedro","Gerardo","Enrique","Adrian","Andres","Cesar","Diego","Esteban","Francisco","Guillermo","Ignacio","Joaquin","Leonel","Lorenzo","Marcos","Nicolas","Omar","Pablo","Ramon","Rene","Salvador","Tomas","Victor","Abel","Alberto","Benito"]
HISPANIC_FEMALE_NAMES = ["Maria","Guadalupe","Rosa","Ana","Carmen","Sofia","Isabel","Elena","Lucia","Patricia","Veronica","Gloria","Alma","Yolanda","Irma","Norma","Leticia","Silvia","Teresa","Martha","Laura","Monica","Adriana","Alicia","Angela","Araceli","Beatriz","Blanca","Brenda","Cristina","Diana","Dolores","Esperanza","Gabriela","Graciela","Imelda","Juanita","Lourdes","Marisol","Mercedes","Olivia","Paola","Rebeca","Rocio","Sandra","Selena","Valeria","Ximena","Yesenia","Carolina"]
HISPANIC_LAST_NAMES = ["Garcia","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Perez","Sanchez","Ramirez","Torres","Flores","Rivera","Gomez","Diaz","Reyes","Morales","Cruz","Ortiz","Gutierrez","Chavez","Ramos","Ruiz","Mendoza","Aguilar","Castillo","Vasquez","Jimenez","Moreno","Herrera","Medina","Castro","Vargas","Guerrero","Munoz","Salinas","Soto","Delgado","Villarreal","Cantu","Garza","Trevino","Salazar","Zamora","Pena","Contreras","Silva","Montoya","Alvarado","Rangel","Cavazos"]
ALASKA_HISPANIC_SHARE = {}
ALASKA_STATEWIDE_HISPANIC_SHARE = 0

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
SENATE_SCHEDULE = {0: [('Kodiak', 1), ('Tongass', 2), ('Barrow', 1)], 1: [('Kodiak', 2), ('Yukon', 1), ('Barrow', 2), ('Klondike', 1)], 2: [('Yukon', 2), ('Tongass', 1), ('Klondike', 2)]}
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
     entries = history["seat_history"].setdefault("President | Republic of Alaska", [])
     if not any(e.get("name") == person.get("name") and e.get("end_year") is None for e in entries):
         entries.append({"name": person.get("name"), "party": person.get("party"), "birth_year": person.get("birth_year"), "age": person.get("age"), "home_city": person.get("home_city"), "home_state": person.get("home_state"), "quality": person.get("quality"), "start_year": person.get("first_elected", history.get("year", STARTING_YEAR)), "end_year": None})
 if history.get("vice_president"):
     person = history["vice_president"]
     entries = history["seat_history"].setdefault("Vice President | Republic of Alaska", [])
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
     return "President | Republic of Alaska"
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
             "Republic of Alaska",
             history["president"]
         )
     )
 if history.get("vice_president"):
     people.append(("vice_president", "Republic of Alaska", history["vice_president"]))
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
     close_seat_holder("President", "Republic of Alaska", name)
     history["president"] = None
 if (
     history.get("vice_president")
     and
     history["vice_president"]["name"] == name
 ):
     close_seat_holder("Vice President", "Republic of Alaska", name)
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
        close_seat_holder("Vice President", "Republic of Alaska", previous.get("name"))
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
    record_seat_holder(record, "Vice President", "Republic of Alaska")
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
 record_election("President", "Republic of Alaska", result)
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
# Exact territory geometry for the Alaska world (Alaska_Cities.svg): one path per city,
# 1 unit = 1 WorldBox zone (8x8 tiles), south edge at the bottom.
# This is presentation data only; election data and election logic are untouched.
SVG_VIEW_W = 112
SVG_VIEW_H = 108
CITY_SVG_PATHS = {'St. Michael': 'M 26,51 L 27,51 L 27,50 L 27,49 L 27,48 L 28,48 L 29,48 L 30,48 L 30,47 L 31,47 L 32,47 L 32,46 L 33,46 L 34,46 L 34,47 L 35,47 L 35,48 L 35,49 L 35,50 L 34,50 L 34,51 L 35,51 L 35,52 L 36,52 L 37,52 L 38,52 L 38,53 L 39,53 L 39,54 L 40,54 L 41,54 L 41,55 L 42,55 L 42,56 L 43,56 L 44,56 L 45,56 L 46,56 L 47,56 L 47,57 L 47,58 L 46,58 L 46,59 L 46,60 L 46,61 L 46,62 L 46,63 L 46,64 L 46,65 L 45,65 L 45,66 L 45,67 L 46,67 L 46,68 L 46,69 L 46,70 L 47,70 L 47,71 L 47,72 L 47,73 L 47,74 L 46,74 L 46,75 L 45,75 L 44,75 L 43,75 L 43,74 L 42,74 L 41,74 L 41,73 L 41,72 L 41,71 L 41,70 L 41,69 L 41,68 L 42,68 L 42,67 L 41,67 L 41,66 L 40,66 L 39,66 L 39,67 L 38,67 L 37,67 L 36,67 L 35,67 L 35,66 L 34,66 L 33,66 L 32,66 L 32,65 L 31,65 L 31,64 L 31,63 L 31,62 L 31,61 L 31,60 L 31,59 L 31,58 L 31,57 L 30,57 L 30,56 L 30,55 L 30,54 L 29,54 L 29,53 L 28,53 L 27,53 L 27,52 L 26,52 Z', 'Nome': 'M 8,35 L 9,35 L 9,36 L 10,36 L 11,36 L 11,37 L 12,37 L 12,38 L 13,38 L 13,37 L 14,37 L 14,38 L 15,38 L 15,37 L 16,37 L 17,37 L 18,37 L 19,37 L 20,37 L 20,36 L 20,35 L 21,35 L 22,35 L 23,35 L 23,36 L 24,36 L 24,37 L 25,37 L 26,37 L 26,38 L 27,38 L 27,37 L 28,37 L 29,37 L 30,37 L 30,38 L 30,39 L 30,40 L 31,40 L 32,40 L 32,41 L 33,41 L 33,42 L 34,42 L 34,43 L 34,44 L 34,45 L 34,46 L 33,46 L 32,46 L 32,47 L 31,47 L 30,47 L 29,47 L 28,47 L 28,48 L 27,48 L 27,49 L 27,50 L 27,51 L 26,51 L 26,52 L 26,53 L 25,53 L 24,53 L 24,54 L 24,55 L 24,56 L 23,56 L 22,56 L 21,56 L 20,56 L 19,56 L 18,56 L 17,56 L 16,56 L 15,56 L 14,56 L 13,56 L 12,56 L 11,56 L 11,57 L 10,57 L 9,57 L 8,57 L 8,56 L 8,55 L 8,54 L 9,54 L 9,53 L 9,52 L 10,52 L 10,51 L 11,51 L 11,50 L 12,50 L 12,49 L 13,49 L 13,50 L 14,50 L 15,50 L 16,50 L 17,50 L 17,49 L 18,49 L 19,49 L 19,48 L 20,48 L 21,48 L 21,47 L 21,46 L 22,46 L 22,45 L 21,45 L 21,44 L 20,44 L 19,44 L 18,44 L 17,44 L 16,44 L 15,44 L 15,45 L 14,45 L 13,45 L 12,45 L 12,44 L 11,44 L 10,44 L 10,43 L 9,43 L 9,42 L 9,41 L 8,41 L 8,40 L 8,39 L 8,38 L 8,37 L 8,36 Z', 'Bethel': 'M 9,57 L 10,57 L 11,57 L 11,56 L 12,56 L 13,56 L 14,56 L 15,56 L 16,56 L 17,56 L 18,56 L 19,56 L 20,56 L 21,56 L 22,56 L 23,56 L 24,56 L 24,55 L 25,55 L 25,54 L 26,54 L 26,53 L 26,52 L 27,52 L 27,53 L 28,53 L 29,53 L 29,54 L 30,54 L 30,55 L 30,56 L 30,57 L 31,57 L 31,58 L 31,59 L 31,60 L 31,61 L 31,62 L 31,63 L 31,64 L 31,65 L 30,65 L 29,65 L 28,65 L 28,64 L 27,64 L 27,65 L 26,65 L 25,65 L 25,66 L 24,66 L 24,65 L 23,65 L 23,64 L 23,63 L 22,63 L 21,63 L 21,62 L 20,62 L 20,63 L 19,63 L 19,64 L 18,64 L 17,64 L 16,64 L 16,63 L 15,63 L 14,63 L 13,63 L 13,62 L 12,62 L 12,61 L 11,61 L 11,60 L 10,60 L 10,59 L 9,59 L 9,58 Z', 'Ketchikan': 'M 98,103 L 99,103 L 99,102 L 100,102 L 101,102 L 101,101 L 102,101 L 103,101 L 104,101 L 105,101 L 106,101 L 107,101 L 108,101 L 108,102 L 108,103 L 109,103 L 109,104 L 109,105 L 110,105 L 111,105 L 112,105 L 112,106 L 112,107 L 112,108 L 111,108 L 110,108 L 109,108 L 108,108 L 107,108 L 106,108 L 105,108 L 104,108 L 103,108 L 102,108 L 101,108 L 101,107 L 100,107 L 100,106 L 99,106 L 99,105 L 98,105 L 98,104 Z', 'Utqiagvik': 'M 25,11 L 26,11 L 26,10 L 27,10 L 27,9 L 27,8 L 28,8 L 29,8 L 29,7 L 30,7 L 31,7 L 32,7 L 32,6 L 33,6 L 34,6 L 35,6 L 36,6 L 37,6 L 38,6 L 39,6 L 39,5 L 40,5 L 41,5 L 41,4 L 42,4 L 43,4 L 43,3 L 43,2 L 44,2 L 44,1 L 44,0 L 45,0 L 46,0 L 47,0 L 48,0 L 49,0 L 50,0 L 50,1 L 51,1 L 52,1 L 52,2 L 53,2 L 54,2 L 55,2 L 55,3 L 56,3 L 56,4 L 56,5 L 57,5 L 58,5 L 58,6 L 59,6 L 59,7 L 58,7 L 58,8 L 58,9 L 57,9 L 57,10 L 57,11 L 56,11 L 55,11 L 55,12 L 55,13 L 54,13 L 53,13 L 52,13 L 52,14 L 51,14 L 50,14 L 50,15 L 49,15 L 48,15 L 48,16 L 48,17 L 47,17 L 47,18 L 46,18 L 46,19 L 45,19 L 45,20 L 44,20 L 43,20 L 43,19 L 42,19 L 41,19 L 40,19 L 39,19 L 39,20 L 40,20 L 40,21 L 40,22 L 40,23 L 39,23 L 38,23 L 37,23 L 37,24 L 36,24 L 36,25 L 35,25 L 34,25 L 34,26 L 33,26 L 32,26 L 31,26 L 30,26 L 29,26 L 28,26 L 28,25 L 27,25 L 27,24 L 27,23 L 27,22 L 27,21 L 26,21 L 26,20 L 26,19 L 26,18 L 25,18 L 25,17 L 25,16 L 25,15 L 25,14 L 25,13 L 25,12 Z', 'Sitka': 'M 90,98 L 91,98 L 91,97 L 92,97 L 92,96 L 93,96 L 94,96 L 95,96 L 95,95 L 96,95 L 97,95 L 97,96 L 98,96 L 99,96 L 99,97 L 100,97 L 101,97 L 101,98 L 102,98 L 102,99 L 102,100 L 102,101 L 101,101 L 101,102 L 100,102 L 99,102 L 99,103 L 98,103 L 98,104 L 97,104 L 97,103 L 96,103 L 96,102 L 95,102 L 95,101 L 94,101 L 94,100 L 93,100 L 92,100 L 91,100 L 90,100 L 90,99 Z', 'Juneau': 'M 82,92 L 83,92 L 83,91 L 84,91 L 84,92 L 84,93 L 84,94 L 84,95 L 85,95 L 86,95 L 87,95 L 87,94 L 87,93 L 88,93 L 88,92 L 89,92 L 89,91 L 90,91 L 91,91 L 92,91 L 92,90 L 92,89 L 93,89 L 93,88 L 93,87 L 93,86 L 93,85 L 94,85 L 95,85 L 96,85 L 97,85 L 98,85 L 99,85 L 100,85 L 100,86 L 100,87 L 101,87 L 101,88 L 101,89 L 102,89 L 102,90 L 102,91 L 103,91 L 103,92 L 103,93 L 103,94 L 104,94 L 104,95 L 104,96 L 105,96 L 105,97 L 106,97 L 106,98 L 107,98 L 107,99 L 108,99 L 108,100 L 108,101 L 107,101 L 106,101 L 105,101 L 104,101 L 103,101 L 102,101 L 102,100 L 102,99 L 102,98 L 101,98 L 101,97 L 100,97 L 99,97 L 99,96 L 98,96 L 97,96 L 97,95 L 96,95 L 95,95 L 95,96 L 94,96 L 93,96 L 92,96 L 92,97 L 91,97 L 91,98 L 90,98 L 90,99 L 89,99 L 88,99 L 87,99 L 87,98 L 86,98 L 85,98 L 84,98 L 84,97 L 83,97 L 83,96 L 83,95 L 82,95 L 82,94 L 82,93 Z', 'Bettles': 'M 43,20 L 44,20 L 45,20 L 45,19 L 46,19 L 46,18 L 47,18 L 47,17 L 48,17 L 48,16 L 48,15 L 49,15 L 50,15 L 50,14 L 51,14 L 52,14 L 52,13 L 53,13 L 54,13 L 55,13 L 55,12 L 55,11 L 56,11 L 57,11 L 57,10 L 57,9 L 58,9 L 59,9 L 59,10 L 60,10 L 60,11 L 60,12 L 61,12 L 61,13 L 61,14 L 62,14 L 63,14 L 63,15 L 63,16 L 63,17 L 63,18 L 63,19 L 62,19 L 62,20 L 61,20 L 61,21 L 60,21 L 60,22 L 60,23 L 60,24 L 60,25 L 59,25 L 58,25 L 58,26 L 58,27 L 57,27 L 56,27 L 55,27 L 55,28 L 55,29 L 54,29 L 53,29 L 52,29 L 51,29 L 50,29 L 49,29 L 48,29 L 47,29 L 47,30 L 46,30 L 46,29 L 45,29 L 45,28 L 45,27 L 45,26 L 44,26 L 44,25 L 44,24 L 43,24 L 43,23 L 43,22 L 43,21 Z', 'Noatak': 'M 9,11 L 10,11 L 10,10 L 11,10 L 11,9 L 12,9 L 13,9 L 14,9 L 14,8 L 15,8 L 16,8 L 17,8 L 18,8 L 19,8 L 20,8 L 21,8 L 22,8 L 22,9 L 23,9 L 24,9 L 24,8 L 25,8 L 26,8 L 27,8 L 27,9 L 27,10 L 26,10 L 26,11 L 25,11 L 25,12 L 25,13 L 25,14 L 25,15 L 25,16 L 25,17 L 25,18 L 26,18 L 26,19 L 26,20 L 26,21 L 27,21 L 27,22 L 27,23 L 27,24 L 27,25 L 27,26 L 27,27 L 27,28 L 26,28 L 26,27 L 25,27 L 25,26 L 25,25 L 24,25 L 23,25 L 22,25 L 21,25 L 21,24 L 20,24 L 19,24 L 19,23 L 18,23 L 18,22 L 17,22 L 16,22 L 16,21 L 15,21 L 14,21 L 14,20 L 14,19 L 13,19 L 13,18 L 12,18 L 11,18 L 10,18 L 10,17 L 10,16 L 10,15 L 9,15 L 9,14 L 9,13 L 9,12 Z', 'Tok': 'M 78,73 L 79,73 L 80,73 L 80,72 L 81,72 L 82,72 L 83,72 L 83,71 L 83,70 L 84,70 L 84,69 L 85,69 L 86,69 L 86,68 L 87,68 L 87,67 L 88,67 L 88,68 L 89,68 L 89,69 L 89,70 L 89,71 L 89,72 L 89,73 L 89,74 L 89,75 L 90,75 L 90,76 L 90,77 L 90,78 L 90,79 L 89,79 L 89,78 L 88,78 L 88,77 L 87,77 L 86,77 L 85,77 L 85,76 L 84,76 L 84,77 L 83,77 L 83,76 L 82,76 L 81,76 L 81,77 L 80,77 L 79,77 L 79,76 L 78,76 L 78,75 L 78,74 Z', 'Whittier': 'M 69,78 L 70,78 L 70,77 L 71,77 L 71,78 L 72,78 L 73,78 L 73,79 L 74,79 L 74,80 L 74,81 L 75,81 L 75,82 L 76,82 L 76,83 L 77,83 L 78,83 L 78,84 L 78,85 L 78,86 L 77,86 L 77,85 L 76,85 L 76,84 L 75,84 L 75,83 L 74,83 L 74,84 L 73,84 L 73,85 L 72,85 L 71,85 L 71,84 L 71,83 L 70,83 L 70,82 L 70,81 L 70,80 L 69,80 L 69,79 Z', 'Dillingham': 'M 19,68 L 20,68 L 20,67 L 21,67 L 22,67 L 22,66 L 23,66 L 23,65 L 24,65 L 24,66 L 25,66 L 25,65 L 26,65 L 27,65 L 27,64 L 28,64 L 28,65 L 29,65 L 30,65 L 31,65 L 32,65 L 32,66 L 33,66 L 34,66 L 35,66 L 35,67 L 36,67 L 37,67 L 38,67 L 39,67 L 39,66 L 40,66 L 41,66 L 41,67 L 42,67 L 42,68 L 41,68 L 41,69 L 41,70 L 41,71 L 41,72 L 40,72 L 39,72 L 39,71 L 38,71 L 38,72 L 37,72 L 37,73 L 36,73 L 36,74 L 35,74 L 34,74 L 33,74 L 32,74 L 31,74 L 30,74 L 29,74 L 28,74 L 27,74 L 27,73 L 26,73 L 25,73 L 24,73 L 23,73 L 22,73 L 21,73 L 21,72 L 20,72 L 20,73 L 19,73 L 19,72 L 19,71 L 19,70 L 19,69 Z', 'Candle': 'M 16,33 L 17,33 L 18,33 L 19,33 L 20,33 L 21,33 L 22,33 L 22,32 L 22,31 L 22,30 L 22,29 L 23,29 L 24,29 L 24,28 L 23,28 L 22,28 L 22,27 L 23,27 L 24,27 L 24,26 L 24,25 L 25,25 L 25,26 L 25,27 L 26,27 L 26,28 L 27,28 L 27,27 L 27,26 L 27,25 L 28,25 L 28,26 L 29,26 L 29,27 L 30,27 L 31,27 L 31,28 L 32,28 L 32,27 L 33,27 L 33,28 L 33,29 L 34,29 L 35,29 L 35,30 L 35,31 L 35,32 L 35,33 L 35,34 L 34,34 L 34,33 L 33,33 L 33,34 L 32,34 L 31,34 L 31,35 L 30,35 L 30,36 L 29,36 L 29,37 L 28,37 L 27,37 L 27,38 L 26,38 L 26,37 L 25,37 L 24,37 L 24,36 L 23,36 L 23,35 L 22,35 L 21,35 L 20,35 L 20,36 L 20,37 L 19,37 L 18,37 L 17,37 L 16,37 L 16,36 L 16,35 L 16,34 Z', 'Kobuk': 'M 29,26 L 30,26 L 31,26 L 32,26 L 33,26 L 34,26 L 34,25 L 35,25 L 36,25 L 36,24 L 37,24 L 37,23 L 38,23 L 39,23 L 40,23 L 40,22 L 40,21 L 40,20 L 39,20 L 39,19 L 40,19 L 41,19 L 42,19 L 43,19 L 43,20 L 43,21 L 43,22 L 43,23 L 43,24 L 44,24 L 44,25 L 44,26 L 45,26 L 45,27 L 45,28 L 45,29 L 46,29 L 46,30 L 47,30 L 47,29 L 48,29 L 49,29 L 50,29 L 51,29 L 52,29 L 52,30 L 52,31 L 52,32 L 51,32 L 51,31 L 50,31 L 49,31 L 48,31 L 48,32 L 47,32 L 46,32 L 46,31 L 45,31 L 44,31 L 43,31 L 42,31 L 41,31 L 40,31 L 40,32 L 39,32 L 38,32 L 37,32 L 37,33 L 36,33 L 36,34 L 36,35 L 35,35 L 35,34 L 35,33 L 35,32 L 35,31 L 35,30 L 35,29 L 34,29 L 33,29 L 33,28 L 33,27 L 32,27 L 32,28 L 31,28 L 31,27 L 30,27 L 29,27 Z', 'Cape Espenberg': 'M 11,26 L 12,26 L 13,26 L 14,26 L 14,25 L 14,24 L 15,24 L 16,24 L 16,25 L 17,25 L 18,25 L 19,25 L 19,26 L 20,26 L 21,26 L 22,26 L 22,27 L 22,28 L 23,28 L 24,28 L 24,29 L 23,29 L 22,29 L 22,30 L 22,31 L 22,32 L 22,33 L 21,33 L 20,33 L 19,33 L 18,33 L 17,33 L 16,33 L 15,33 L 14,33 L 14,32 L 14,31 L 13,31 L 12,31 L 12,30 L 11,30 L 11,29 L 11,28 L 11,27 Z', 'Delta Junction': 'M 77,66 L 78,66 L 78,65 L 79,65 L 79,64 L 80,64 L 80,63 L 80,62 L 80,61 L 80,60 L 80,59 L 79,59 L 79,58 L 80,58 L 81,58 L 82,58 L 83,58 L 84,58 L 85,58 L 86,58 L 87,58 L 88,58 L 88,59 L 88,60 L 88,61 L 88,62 L 88,63 L 88,64 L 88,65 L 88,66 L 88,67 L 87,67 L 87,68 L 86,68 L 86,69 L 85,69 L 84,69 L 84,70 L 83,70 L 83,71 L 83,72 L 82,72 L 81,72 L 80,72 L 79,72 L 78,72 L 78,71 L 77,71 L 77,70 L 77,69 L 77,68 L 77,67 Z', 'York': 'M 7,31 L 8,31 L 8,30 L 8,29 L 8,28 L 8,27 L 8,26 L 8,25 L 9,25 L 10,25 L 10,24 L 11,24 L 12,24 L 13,24 L 14,24 L 14,25 L 14,26 L 13,26 L 12,26 L 11,26 L 11,27 L 11,28 L 11,29 L 11,30 L 12,30 L 12,31 L 13,31 L 14,31 L 14,32 L 14,33 L 15,33 L 16,33 L 16,34 L 16,35 L 16,36 L 16,37 L 15,37 L 15,38 L 14,38 L 14,37 L 13,37 L 13,38 L 12,38 L 12,37 L 11,37 L 11,36 L 10,36 L 9,36 L 9,35 L 8,35 L 8,36 L 8,37 L 7,37 L 7,36 L 7,35 L 7,34 L 7,33 L 7,32 Z', 'Galena': 'M 29,36 L 30,36 L 30,35 L 31,35 L 31,34 L 32,34 L 33,34 L 33,33 L 34,33 L 34,34 L 35,34 L 35,35 L 36,35 L 36,36 L 37,36 L 37,37 L 37,38 L 38,38 L 39,38 L 40,38 L 41,38 L 42,38 L 43,38 L 44,38 L 44,39 L 44,40 L 44,41 L 44,42 L 44,43 L 43,43 L 42,43 L 41,43 L 40,43 L 39,43 L 38,43 L 38,44 L 37,44 L 36,44 L 35,44 L 35,45 L 35,46 L 34,46 L 34,45 L 34,44 L 34,43 L 34,42 L 33,42 L 33,41 L 32,41 L 32,40 L 31,40 L 30,40 L 30,39 L 30,38 L 30,37 L 29,37 Z', 'Wasilla': 'M 63,71 L 64,71 L 64,70 L 64,69 L 65,69 L 66,69 L 67,69 L 68,69 L 69,69 L 69,68 L 70,68 L 70,67 L 71,67 L 71,68 L 71,69 L 72,69 L 72,68 L 73,68 L 74,68 L 74,67 L 75,67 L 75,68 L 76,68 L 77,68 L 77,69 L 77,70 L 77,71 L 78,71 L 78,72 L 79,72 L 80,72 L 80,73 L 79,73 L 78,73 L 78,74 L 78,75 L 77,75 L 76,75 L 76,76 L 75,76 L 74,76 L 74,75 L 73,75 L 72,75 L 71,75 L 70,75 L 70,76 L 70,77 L 70,78 L 69,78 L 69,79 L 68,79 L 67,79 L 66,79 L 66,78 L 65,78 L 65,77 L 65,76 L 64,76 L 64,75 L 63,75 L 63,74 L 63,73 L 63,72 Z', 'Fort Yukon': 'M 55,27 L 56,27 L 57,27 L 58,27 L 59,27 L 60,27 L 60,26 L 60,25 L 60,24 L 60,23 L 60,22 L 60,21 L 61,21 L 61,20 L 62,20 L 63,20 L 64,20 L 65,20 L 66,20 L 67,20 L 68,20 L 69,20 L 69,19 L 70,19 L 71,19 L 72,19 L 72,20 L 73,20 L 74,20 L 75,20 L 75,21 L 76,21 L 77,21 L 78,21 L 79,21 L 79,20 L 80,20 L 81,20 L 82,20 L 83,20 L 84,20 L 85,20 L 85,21 L 86,21 L 87,21 L 88,21 L 88,22 L 89,22 L 89,23 L 89,24 L 89,25 L 89,26 L 89,27 L 89,28 L 89,29 L 89,30 L 88,30 L 88,31 L 87,31 L 87,32 L 86,32 L 85,32 L 85,33 L 84,33 L 83,33 L 82,33 L 81,33 L 80,33 L 79,33 L 78,33 L 77,33 L 76,33 L 75,33 L 74,33 L 74,32 L 73,32 L 72,32 L 71,32 L 71,33 L 70,33 L 69,33 L 68,33 L 68,34 L 67,34 L 67,35 L 66,35 L 66,36 L 65,36 L 64,36 L 63,36 L 63,37 L 62,37 L 61,37 L 61,36 L 60,36 L 59,36 L 59,35 L 58,35 L 57,35 L 57,34 L 56,34 L 56,33 L 56,32 L 55,32 L 55,31 L 55,30 L 55,29 L 55,28 Z', 'Talkeetna': 'M 59,62 L 60,62 L 60,61 L 60,60 L 61,60 L 62,60 L 63,60 L 64,60 L 65,60 L 66,60 L 67,60 L 67,59 L 68,59 L 68,58 L 69,58 L 69,57 L 70,57 L 70,56 L 71,56 L 71,55 L 72,55 L 73,55 L 73,54 L 74,54 L 74,53 L 75,53 L 76,53 L 76,52 L 76,51 L 77,51 L 78,51 L 79,51 L 79,52 L 80,52 L 81,52 L 81,53 L 82,53 L 83,53 L 83,54 L 84,54 L 85,54 L 86,54 L 87,54 L 88,54 L 88,55 L 88,56 L 88,57 L 88,58 L 87,58 L 86,58 L 85,58 L 84,58 L 83,58 L 82,58 L 81,58 L 80,58 L 79,58 L 79,59 L 80,59 L 80,60 L 80,61 L 80,62 L 80,63 L 80,64 L 79,64 L 79,65 L 78,65 L 78,66 L 77,66 L 77,67 L 77,68 L 76,68 L 75,68 L 75,67 L 74,67 L 74,68 L 73,68 L 72,68 L 72,69 L 71,69 L 71,68 L 71,67 L 70,67 L 70,68 L 69,68 L 69,69 L 68,69 L 67,69 L 66,69 L 65,69 L 65,68 L 64,68 L 64,67 L 63,67 L 62,67 L 61,67 L 61,66 L 60,66 L 60,65 L 59,65 L 59,64 L 59,63 Z', 'Lake Minchumina': 'M 34,46 L 35,46 L 35,45 L 35,44 L 36,44 L 37,44 L 38,44 L 38,43 L 39,43 L 40,43 L 41,43 L 42,43 L 43,43 L 44,43 L 45,43 L 46,43 L 47,43 L 48,43 L 49,43 L 50,43 L 50,42 L 51,42 L 52,42 L 53,42 L 53,43 L 53,44 L 53,45 L 54,45 L 55,45 L 55,46 L 55,47 L 55,48 L 54,48 L 54,49 L 53,49 L 53,50 L 53,51 L 53,52 L 53,53 L 53,54 L 53,55 L 52,55 L 52,54 L 51,54 L 50,54 L 50,53 L 49,53 L 48,53 L 48,52 L 47,52 L 46,52 L 46,51 L 45,51 L 44,51 L 43,51 L 42,51 L 41,51 L 40,51 L 39,51 L 38,51 L 38,52 L 37,52 L 36,52 L 35,52 L 35,51 L 34,51 L 34,50 L 35,50 L 35,49 L 35,48 L 35,47 L 34,47 Z M 38,46 L 38,47 L 38,48 L 39,48 L 39,49 L 40,49 L 41,49 L 42,49 L 43,49 L 43,50 L 44,50 L 44,49 L 45,49 L 45,48 L 45,47 L 44,47 L 43,47 L 43,46 L 42,46 L 41,46 L 40,46 L 39,46 Z', 'Prudhoe Bay': 'M 58,7 L 59,7 L 60,7 L 61,7 L 62,7 L 63,7 L 64,7 L 64,8 L 65,8 L 66,8 L 66,7 L 67,7 L 68,7 L 69,7 L 69,8 L 70,8 L 70,9 L 71,9 L 72,9 L 72,10 L 71,10 L 71,11 L 71,12 L 70,12 L 69,12 L 69,13 L 69,14 L 68,14 L 68,15 L 68,16 L 68,17 L 68,18 L 68,19 L 67,19 L 67,20 L 66,20 L 65,20 L 64,20 L 63,20 L 62,20 L 62,19 L 63,19 L 63,18 L 63,17 L 63,16 L 63,15 L 63,14 L 62,14 L 61,14 L 61,13 L 61,12 L 60,12 L 60,11 L 60,10 L 59,10 L 59,9 L 58,9 L 58,8 Z', 'Anchorage': 'M 54,88 L 55,88 L 55,87 L 55,86 L 56,86 L 56,85 L 57,85 L 57,84 L 57,83 L 58,83 L 58,82 L 59,82 L 59,81 L 59,80 L 60,80 L 60,79 L 61,79 L 61,78 L 62,78 L 62,77 L 62,76 L 63,76 L 63,75 L 64,75 L 64,76 L 65,76 L 65,77 L 65,78 L 66,78 L 66,79 L 67,79 L 68,79 L 69,79 L 69,80 L 69,81 L 69,82 L 69,83 L 70,83 L 70,84 L 71,84 L 71,85 L 72,85 L 72,86 L 71,86 L 71,87 L 70,87 L 70,88 L 70,89 L 69,89 L 69,90 L 69,91 L 68,91 L 68,92 L 68,93 L 67,93 L 67,94 L 66,94 L 66,95 L 65,95 L 65,96 L 64,96 L 63,96 L 63,97 L 62,97 L 62,98 L 61,98 L 61,97 L 60,97 L 60,98 L 59,98 L 59,97 L 58,97 L 57,97 L 56,97 L 55,97 L 55,96 L 54,96 L 54,95 L 54,94 L 54,93 L 54,92 L 54,91 L 54,90 L 54,89 Z', 'Lime Village': 'M 45,65 L 46,65 L 46,64 L 46,63 L 46,62 L 46,61 L 46,60 L 46,59 L 46,58 L 47,58 L 47,57 L 48,57 L 49,57 L 50,57 L 50,58 L 51,58 L 52,58 L 53,58 L 53,59 L 54,59 L 55,59 L 55,60 L 56,60 L 56,61 L 57,61 L 58,61 L 58,62 L 59,62 L 59,63 L 59,64 L 59,65 L 58,65 L 57,65 L 57,66 L 56,66 L 56,67 L 55,67 L 55,68 L 55,69 L 55,70 L 54,70 L 53,70 L 53,71 L 54,71 L 54,72 L 55,72 L 55,73 L 56,73 L 56,74 L 56,75 L 57,75 L 57,76 L 56,76 L 56,77 L 55,77 L 55,78 L 54,78 L 54,79 L 53,79 L 52,79 L 51,79 L 51,78 L 50,78 L 50,77 L 49,77 L 49,76 L 48,76 L 48,75 L 47,75 L 47,74 L 47,73 L 47,72 L 47,71 L 47,70 L 46,70 L 46,69 L 46,68 L 46,67 L 45,67 L 45,66 Z', 'Willow': 'M 53,70 L 54,70 L 55,70 L 55,69 L 55,68 L 55,67 L 56,67 L 56,66 L 57,66 L 57,65 L 58,65 L 59,65 L 60,65 L 60,66 L 61,66 L 61,67 L 62,67 L 63,67 L 64,67 L 64,68 L 65,68 L 65,69 L 64,69 L 64,70 L 64,71 L 63,71 L 63,72 L 63,73 L 63,74 L 63,75 L 63,76 L 62,76 L 62,77 L 61,77 L 60,77 L 59,77 L 58,77 L 57,77 L 56,77 L 56,76 L 57,76 L 57,75 L 56,75 L 56,74 L 56,73 L 55,73 L 55,72 L 54,72 L 54,71 L 53,71 Z', 'Tanana': 'M 36,33 L 37,33 L 37,32 L 38,32 L 39,32 L 40,32 L 40,31 L 41,31 L 42,31 L 43,31 L 44,31 L 45,31 L 46,31 L 46,32 L 47,32 L 48,32 L 48,31 L 49,31 L 50,31 L 51,31 L 51,32 L 52,32 L 52,31 L 52,30 L 52,29 L 53,29 L 54,29 L 55,29 L 55,30 L 55,31 L 55,32 L 56,32 L 56,33 L 56,34 L 57,34 L 57,35 L 58,35 L 59,35 L 59,36 L 60,36 L 61,36 L 61,37 L 60,37 L 60,38 L 59,38 L 59,39 L 58,39 L 57,39 L 57,40 L 56,40 L 55,40 L 55,41 L 54,41 L 53,41 L 53,42 L 52,42 L 51,42 L 50,42 L 50,43 L 49,43 L 48,43 L 47,43 L 46,43 L 45,43 L 44,43 L 44,42 L 44,41 L 44,40 L 44,39 L 44,38 L 43,38 L 42,38 L 41,38 L 40,38 L 39,38 L 38,38 L 37,38 L 37,37 L 37,36 L 36,36 L 36,35 L 36,34 Z', 'Gordon': 'M 67,19 L 68,19 L 68,18 L 68,17 L 68,16 L 68,15 L 68,14 L 69,14 L 69,13 L 69,12 L 70,12 L 71,12 L 71,11 L 71,10 L 72,10 L 73,10 L 74,10 L 75,10 L 76,10 L 77,10 L 78,10 L 79,10 L 80,10 L 81,10 L 82,10 L 83,10 L 84,10 L 84,11 L 85,11 L 86,11 L 86,12 L 87,12 L 87,13 L 88,13 L 88,14 L 89,14 L 89,15 L 89,16 L 89,17 L 89,18 L 89,19 L 89,20 L 89,21 L 89,22 L 88,22 L 88,21 L 87,21 L 86,21 L 85,21 L 85,20 L 84,20 L 83,20 L 82,20 L 81,20 L 80,20 L 79,20 L 79,21 L 78,21 L 77,21 L 76,21 L 75,21 L 75,20 L 74,20 L 73,20 L 72,20 L 72,19 L 71,19 L 70,19 L 69,19 L 69,20 L 68,20 L 67,20 Z', 'Fairbanks': 'M 53,41 L 54,41 L 55,41 L 55,40 L 56,40 L 57,40 L 57,39 L 58,39 L 59,39 L 59,38 L 60,38 L 60,37 L 61,37 L 62,37 L 63,37 L 63,36 L 64,36 L 65,36 L 66,36 L 66,35 L 67,35 L 67,34 L 68,34 L 68,33 L 69,33 L 70,33 L 71,33 L 71,32 L 72,32 L 73,32 L 74,32 L 74,33 L 75,33 L 76,33 L 77,33 L 78,33 L 79,33 L 80,33 L 81,33 L 82,33 L 83,33 L 84,33 L 85,33 L 85,32 L 86,32 L 87,32 L 87,31 L 88,31 L 88,30 L 89,30 L 89,31 L 89,32 L 89,33 L 89,34 L 89,35 L 89,36 L 89,37 L 89,38 L 89,39 L 89,40 L 89,41 L 89,42 L 88,42 L 88,43 L 88,44 L 88,45 L 88,46 L 88,47 L 88,48 L 88,49 L 88,50 L 88,51 L 88,52 L 88,53 L 88,54 L 87,54 L 86,54 L 85,54 L 84,54 L 83,54 L 83,53 L 82,53 L 81,53 L 81,52 L 80,52 L 79,52 L 79,51 L 78,51 L 77,51 L 76,51 L 76,52 L 76,53 L 75,53 L 74,53 L 74,54 L 73,54 L 73,55 L 72,55 L 71,55 L 71,56 L 70,56 L 70,57 L 69,57 L 69,58 L 68,58 L 68,59 L 67,59 L 67,60 L 66,60 L 65,60 L 64,60 L 63,60 L 62,60 L 61,60 L 60,60 L 59,60 L 59,59 L 58,59 L 57,59 L 57,58 L 56,58 L 56,57 L 55,57 L 55,56 L 54,56 L 54,55 L 53,55 L 53,54 L 53,53 L 53,52 L 53,51 L 53,50 L 53,49 L 54,49 L 54,48 L 55,48 L 55,47 L 55,46 L 55,45 L 54,45 L 53,45 L 53,44 L 53,43 L 53,42 Z', 'Port Heiden': 'M 21,89 L 22,89 L 22,88 L 22,87 L 22,86 L 23,86 L 23,87 L 24,87 L 25,87 L 26,87 L 26,86 L 27,86 L 28,86 L 29,86 L 30,86 L 30,85 L 31,85 L 31,84 L 32,84 L 32,83 L 33,83 L 33,82 L 34,82 L 35,82 L 36,82 L 36,81 L 37,81 L 38,81 L 38,80 L 39,80 L 39,79 L 40,79 L 40,78 L 41,78 L 41,77 L 42,77 L 42,76 L 43,76 L 44,76 L 44,75 L 45,75 L 46,75 L 46,74 L 47,74 L 47,75 L 48,75 L 48,76 L 49,76 L 49,77 L 50,77 L 50,78 L 51,78 L 51,79 L 52,79 L 52,80 L 51,80 L 50,80 L 49,80 L 49,81 L 49,82 L 48,82 L 48,83 L 48,84 L 47,84 L 47,85 L 46,85 L 46,86 L 45,86 L 45,87 L 44,87 L 44,88 L 43,88 L 43,89 L 42,89 L 42,90 L 41,90 L 41,91 L 40,91 L 39,91 L 39,92 L 38,92 L 37,92 L 37,93 L 36,93 L 35,93 L 35,94 L 34,94 L 33,94 L 32,94 L 31,94 L 31,95 L 30,95 L 29,95 L 28,95 L 27,95 L 27,96 L 26,96 L 25,96 L 24,96 L 23,96 L 22,96 L 22,95 L 22,94 L 22,93 L 22,92 L 21,92 L 21,91 L 21,90 Z', 'Kodiak': 'M 33,97 L 34,97 L 34,96 L 34,95 L 35,95 L 36,95 L 37,95 L 37,94 L 38,94 L 39,94 L 39,93 L 40,93 L 41,93 L 42,93 L 43,93 L 44,93 L 45,93 L 45,94 L 46,94 L 46,95 L 47,95 L 47,96 L 47,97 L 46,97 L 46,98 L 45,98 L 45,99 L 45,100 L 44,100 L 44,101 L 43,101 L 42,101 L 41,101 L 40,101 L 40,102 L 39,102 L 38,102 L 37,102 L 36,102 L 35,102 L 34,102 L 33,102 L 33,101 L 33,100 L 33,99 L 33,98 Z', 'Cold Bay': 'M 2,83 L 3,83 L 3,82 L 4,82 L 4,83 L 5,83 L 6,83 L 7,83 L 7,84 L 8,84 L 9,84 L 9,85 L 10,85 L 10,86 L 11,86 L 12,86 L 12,87 L 13,87 L 14,87 L 15,87 L 16,87 L 17,87 L 18,87 L 19,87 L 20,87 L 21,87 L 22,87 L 22,88 L 22,89 L 21,89 L 21,90 L 21,91 L 21,92 L 22,92 L 22,93 L 22,94 L 22,95 L 22,96 L 21,96 L 20,96 L 19,96 L 18,96 L 17,96 L 16,96 L 15,96 L 14,96 L 13,96 L 12,96 L 11,96 L 10,96 L 9,96 L 8,96 L 8,95 L 7,95 L 6,95 L 5,95 L 5,94 L 5,93 L 4,93 L 4,92 L 4,91 L 4,90 L 3,90 L 3,91 L 2,91 L 2,90 L 2,89 L 2,88 L 2,87 L 2,86 L 2,85 L 2,84 Z', 'Gambell': 'M 0,43 L 1,43 L 1,42 L 2,42 L 2,41 L 3,41 L 4,41 L 5,41 L 6,41 L 7,41 L 7,42 L 8,42 L 8,43 L 9,43 L 9,44 L 9,45 L 10,45 L 11,45 L 11,46 L 11,47 L 11,48 L 11,49 L 11,50 L 10,50 L 9,50 L 8,50 L 7,50 L 6,50 L 6,49 L 5,49 L 5,48 L 4,48 L 4,47 L 3,47 L 3,46 L 2,46 L 1,46 L 0,46 L 0,45 L 0,44 Z'}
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
    """Generate an SVG containing the Alaska city map and representative results only."""
    output_file = "alaska_election_map_" + str(current_year) + ".svg"
    scale = 7.0
    width = 1800
    height = int(85 + SVG_VIEW_H * scale + 40)
    svg_parts = []
    svg_parts.append('<?xml version="1.0" encoding="UTF-8"?>')
    svg_parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
    )
    svg_parts.append('<title>Republic of Alaska Representative Election Map</title>')
    svg_parts.append(f'<rect width="{width}" height="{height}" fill="white"/>')
    svg_parts.append(
        '<text x="30" y="38" font-family="Arial" font-size="24" '
        'font-weight="bold">REPUBLIC OF ALASKA</text>'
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
    """The Alaska world has no baked property registry yet, so there is nothing to update."""
    return
history = None
current_year = STARTING_YEAR
def main(mode=None):
 global CANDIDATES_USED_THIS_YEAR, history, current_year, HISTORY_FILE
 if mode is None:
     parser = argparse.ArgumentParser(
         description="Republic of Alaska election simulator"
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
         help="Path to Alaska.json.",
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
     "REPUBLIC OF ALASKA ELECTION"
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
