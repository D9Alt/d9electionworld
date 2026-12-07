# Republic of Arizona election simulator - generated from the NorCal simulator system for the Arizona WorldBox world.
import random
import json
import argparse
import os
import tempfile
# Embedded religion data and city-weighted assignment logic.
# ============================================================
# REPUBLIC OF ARIZONA - ARIZONA WORLDBOX WORLD
# Built from the user's Arizona WorldBox map (map.wbox): 42 cities, 7 kingdoms
# (kingdoms act as the republic's "states"), populations = living citizens.
# ============================================================
# Religious makeup of every city, as raw head-counts that sum to the city's
# population.  Tradition shares follow Pew Religious Landscape / PRRI-style
# Arizona profiles for each city's community type (Rio Grande Valley and border
# towns heavily Catholic, East Arizona / Panhandle Baptist and non-denominational,
# metro areas and college towns with large unaffiliated shares).
# city, state, population, [Baptist, Catholic, Methodist, Non-denominational, Other Faith, Unaffiliated], attendance percent
RELIGION_ROWS = [('Nogales', 'Saguaro', 690, [69, 172, 69, 104, 69, 207], 35), ('Teec Nos Pos', 'Navajo', 447, [45, 112, 45, 67, 45, 133], 35), ('Flagstaff', 'Coconino Ridge', 470, [47, 118, 47, 70, 47, 141], 35), ('Prescott', 'Rio Colorado', 479, [48, 120, 48, 72, 48, 143], 35), ('Tucson', 'Saguaro', 821, [82, 205, 82, 123, 82, 247], 35), ('Red Rock', 'Navajo', 462, [46, 116, 46, 69, 46, 139], 35), ('Willcox', 'Gila', 421, [42, 105, 42, 63, 42, 127], 35), ('Sedona', 'Coconino Ridge', 421, [42, 105, 42, 63, 42, 127], 35), ('Kayenta', 'Navajo', 474, [47, 118, 47, 71, 47, 144], 35), ('Sierra Vista', 'Saguaro', 308, [31, 77, 31, 46, 31, 92], 35), ('Phoenix', 'Rio Colorado', 936, [94, 234, 94, 140, 94, 280], 35), ('Lake Havasu City', 'Rio Colorado', 754, [75, 188, 75, 113, 75, 228], 35), ('Safford', 'Gila', 375, [38, 94, 38, 56, 38, 111], 35), ('Bisbee', 'Saguaro', 232, [23, 58, 23, 35, 23, 70], 35), ('Kingman', 'Grand Canyon', 586, [59, 146, 59, 88, 59, 175], 35), ('Williams', 'Grand Canyon', 545, [54, 136, 54, 82, 54, 165], 35), ('Saint Johns', 'Gila', 419, [42, 105, 42, 63, 42, 125], 35), ('Grand Canyon Village', 'Grand Canyon', 255, [26, 64, 26, 38, 26, 75], 35), ('Holbrook', 'Coconino Ridge', 400, [40, 100, 40, 60, 40, 120], 35), ('Yuma', 'Saguaro', 481, [48, 120, 48, 72, 48, 145], 35), ('Parker', 'Rio Colorado', 284, [28, 71, 28, 43, 28, 86], 35), ('Winslow', 'Coconino Ridge', 365, [36, 91, 36, 55, 36, 111], 35), ('Bullhead City', 'Grand Canyon', 185, [18, 46, 18, 28, 18, 57], 35), ('Page', 'Navajo', 337, [34, 84, 34, 51, 34, 100], 35), ('Tuba City', 'Navajo', 493, [49, 123, 49, 74, 49, 149], 35), ('Quartzsite', 'Rio Colorado', 299, [30, 75, 30, 45, 30, 89], 35), ('Littlefield', 'Grand Canyon', 444, [44, 111, 44, 67, 44, 134], 35), ('Havasupai', 'Navajo', 377, [38, 94, 38, 57, 38, 112], 35), ('Fredonia', 'Grand Canyon', 459, [46, 115, 46, 69, 46, 137], 35), ('Mesa', 'Gila', 729, [73, 182, 73, 109, 73, 219], 35)]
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
# City PVI reference (Arizona):
# - Each value is the city's Republican share of the two-party vote on a 0-100
#   rightward scale, built from the 2024 presidential returns of the real
#   county each city sits in (Arizona Secretary of State / AP county margins),
#   adjusted toward the city's own partisanship where the city differs sharply
#   from its county (e.g. Houston vs Harris County, College Station vs Brazos).
# - There is no Weaverville-style hub city in Arizona: the hub boost is disabled.
#
CITY_PVI_REFERENCE = {'Nogales': 25, 'Teec Nos Pos': 25, 'Flagstaff': 30, 'Prescott': 68, 'Tucson': 35, 'Red Rock': 55, 'Willcox': 65, 'Sedona': 45, 'Kayenta': 25, 'Sierra Vista': 55, 'Phoenix': 45, 'Lake Havasu City': 72, 'Safford': 65, 'Bisbee': 35, 'Kingman': 70, 'Williams': 65, 'Saint Johns': 75, 'Grand Canyon Village': 40, 'Holbrook': 55, 'Yuma': 55, 'Parker': 60, 'Winslow': 45, 'Bullhead City': 70, 'Page': 55, 'Tuba City': 25, 'Quartzsite': 72, 'Littlefield': 75, 'Havasupai': 25, 'Fredonia': 70, 'Mesa': 58}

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
WEAVERVILLE_HUB_CITY = "__no_hub_city__"  # Arizona has no hub city; boost disabled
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
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Arizona.json")
STARTING_YEAR = 2026
RETIREMENT_DEATH_START_AGE = 80
RETIREMENT_DEATH_CERTAIN_AGE = 110
RETIREMENT_DEATH_MAX_PROBABILITY = 0.99
# ============================================================
# REPUBLIC OF ARIZONA
# FIXED CITY POPULATIONS AND VOTER REGISTRATION BASELINES
# ============================================================
# Voter registration baselines.  Arizona does NOT register voters by party, so each
# city's Republican / Democratic / independent counts are modeled from real data:
#   * two-party lean  = 2024 presidential result of the city's real county
#                       (Arizona SOS / AP margins), adjusted for city-vs-county gaps;
#   * independents    = movable voters, larger in swing-leaning cities, college
#                       towns and big metros, smaller in lopsided cities.
# Every city's three counts sum exactly to its WorldBox population.
CITY_DATA = {'Saguaro': {'Nogales': {'population': 690, 'independents': 166}, 'Tucson': {'population': 821, 'independents': 197}, 'Sierra Vista': {'population': 308, 'independents': 74}, 'Bisbee': {'population': 232, 'independents': 56}, 'Yuma': {'population': 481, 'independents': 115}}, 'Navajo': {'Teec Nos Pos': {'population': 447, 'independents': 107}, 'Red Rock': {'population': 462, 'independents': 111}, 'Kayenta': {'population': 474, 'independents': 114}, 'Page': {'population': 337, 'independents': 81}, 'Tuba City': {'population': 493, 'independents': 118}, 'Havasupai': {'population': 377, 'independents': 90}}, 'Coconino Ridge': {'Flagstaff': {'population': 470, 'independents': 113}, 'Sedona': {'population': 421, 'independents': 101}, 'Holbrook': {'population': 400, 'independents': 96}, 'Winslow': {'population': 365, 'independents': 88}}, 'Rio Colorado': {'Prescott': {'population': 479, 'independents': 115}, 'Phoenix': {'population': 936, 'independents': 225}, 'Lake Havasu City': {'population': 754, 'independents': 181}, 'Parker': {'population': 284, 'independents': 68}, 'Quartzsite': {'population': 299, 'independents': 72}}, 'Gila': {'Willcox': {'population': 421, 'independents': 101}, 'Safford': {'population': 375, 'independents': 90}, 'Saint Johns': {'population': 419, 'independents': 101}, 'Mesa': {'population': 729, 'independents': 175}}, 'Grand Canyon': {'Kingman': {'population': 586, 'independents': 141}, 'Williams': {'population': 545, 'independents': 131}, 'Grand Canyon Village': {'population': 255, 'independents': 61}, 'Bullhead City': {'population': 185, 'independents': 44}, 'Littlefield': {'population': 444, 'independents': 107}, 'Fredonia': {'population': 459, 'independents': 110}}}

# Registration is a simulation estimate, not an official Arizona party roll.
# Use the same enrollment assumption in every city, without religion or party
# affecting eligibility. Preserve each city's target two-party lean after the
# neutral independent split, rather than silently pulling every city to 50/50.
MODELED_ENROLLMENT_RATE = 0.663
REGISTRATION_MODEL = {'version': 2, 'official_party_registration': False, 'state_has_party_registration': True, 'modeled_enrollment_rate': 0.663, 'assumed_adult_share': 0.78, 'assumed_adult_enrollment': 0.85, 'reference_party_shares': {'Democrat': 0.3, 'Republican': 0.35, 'Other': 0.35}, 'sources': [{'note': 'Assigned Arizona game affiliation assumptions; not official registration counts. Local affiliation is smoothed and separate from voting preference.'}], 'method': 'Dated statewide registration shares calibrated to the saved world population; local affiliation is a smoothed game estimate, not official city records. Adult share and adult enrollment are assumptions. Voting preference is modeled separately.', 'other_definition': 'Unaffiliated and minor-party registrations combined; not all are Independent Party members.', 'election_method': 'Separate city voting-preference buckets preserve local partisan lean with neutral independents; affiliation is not treated as a guaranteed vote.'}
REGISTRATION_REPUBLICAN_SHARES = {'Nogales': 0.3574592061142225, 'Tucson': 0.43175691560015955, 'Sierra Vista': 0.5641752898758308, 'Bisbee': 0.43175691560015955, 'Yuma': 0.5641752898758308, 'Teec Nos Pos': 0.3574592061142225, 'Red Rock': 0.5641752898758308, 'Kayenta': 0.3574592061142225, 'Page': 0.5641752898758308, 'Tuba City': 0.3574592061142225, 'Havasupai': 0.3574592061142225, 'Flagstaff': 0.3957860231313912, 'Sedona': 0.49931324424500995, 'Holbrook': 0.5641752898758308, 'Winslow': 0.49931324424500995, 'Prescott': 0.6496817496110929, 'Phoenix': 0.49931324424500995, 'Lake Havasu City': 0.67734322312794, 'Parker': 0.5965814686360293, 'Quartzsite': 0.67734322312794, 'Willcox': 0.6294981350973659, 'Safford': 0.6294981350973659, 'Saint Johns': 0.6988414274216581, 'Mesa': 0.5835810820424273, 'Kingman': 0.6633887660641072, 'Williams': 0.6294981350973659, 'Grand Canyon Village': 0.466086303069075, 'Bullhead City': 0.6633887660641072, 'Littlefield': 0.6988414274216581, 'Fredonia': 0.6633887660641072}
REGISTRATION_OTHER_SHARE = 0.35
def modeled_city_registration(data, republican_share, affiliation_share=None):
    population = data["population"]
    registered = round(population * MODELED_ENROLLMENT_RATE)
    other = round(registered * REGISTRATION_OTHER_SHARE)
    republican = round((registered-other) * (affiliation_share if affiliation_share is not None else 0.5384615384615385))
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
# ARIZONA NAME POOLS (Hispanic share of each city follows Census figures)
# ------------------------------------------------------------
HISPANIC_MALE_NAMES = ["Jose","Juan","Luis","Carlos","Miguel","Jesus","Manuel","Ricardo","Roberto","Alejandro","Javier","Fernando","Eduardo","Mario","Raul","Rafael","Sergio","Armando","Hector","Ernesto","Gilberto","Rolando","Arturo","Oscar","Pedro","Gerardo","Enrique","Adrian","Andres","Cesar","Diego","Esteban","Francisco","Guillermo","Ignacio","Joaquin","Leonel","Lorenzo","Marcos","Nicolas","Omar","Pablo","Ramon","Rene","Salvador","Tomas","Victor","Abel","Alberto","Benito"]
HISPANIC_FEMALE_NAMES = ["Maria","Guadalupe","Rosa","Ana","Carmen","Sofia","Isabel","Elena","Lucia","Patricia","Veronica","Gloria","Alma","Yolanda","Irma","Norma","Leticia","Silvia","Teresa","Martha","Laura","Monica","Adriana","Alicia","Angela","Araceli","Beatriz","Blanca","Brenda","Cristina","Diana","Dolores","Esperanza","Gabriela","Graciela","Imelda","Juanita","Lourdes","Marisol","Mercedes","Olivia","Paola","Rebeca","Rocio","Sandra","Selena","Valeria","Ximena","Yesenia","Carolina"]
HISPANIC_LAST_NAMES = ["Garcia","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Perez","Sanchez","Ramirez","Torres","Flores","Rivera","Gomez","Diaz","Reyes","Morales","Cruz","Ortiz","Gutierrez","Chavez","Ramos","Ruiz","Mendoza","Aguilar","Castillo","Vasquez","Jimenez","Moreno","Herrera","Medina","Castro","Vargas","Guerrero","Munoz","Salinas","Soto","Delgado","Villarreal","Cantu","Garza","Trevino","Salazar","Zamora","Pena","Contreras","Silva","Montoya","Alvarado","Rangel","Cavazos"]
ARIZONA_HISPANIC_SHARE = {}
ARIZONA_STATEWIDE_HISPANIC_SHARE = 0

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
SENATE_SCHEDULE = {0: [('Saguaro', 1), ('Coconino Ridge', 2), ('Rio Colorado', 1), ('Grand Canyon', 2)], 1: [('Saguaro', 2), ('Navajo', 1), ('Rio Colorado', 2), ('Gila', 1)], 2: [('Navajo', 2), ('Coconino Ridge', 1), ('Gila', 2), ('Grand Canyon', 1)]}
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
     entries = history["seat_history"].setdefault("President | Republic of Arizona", [])
     if not any(e.get("name") == person.get("name") and e.get("end_year") is None for e in entries):
         entries.append({"name": person.get("name"), "party": person.get("party"), "birth_year": person.get("birth_year"), "age": person.get("age"), "home_city": person.get("home_city"), "home_state": person.get("home_state"), "quality": person.get("quality"), "start_year": person.get("first_elected", history.get("year", STARTING_YEAR)), "end_year": None})
 if history.get("vice_president"):
     person = history["vice_president"]
     entries = history["seat_history"].setdefault("Vice President | Republic of Arizona", [])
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
     return "President | Republic of Arizona"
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
             "Republic of Arizona",
             history["president"]
         )
     )
 if history.get("vice_president"):
     people.append(("vice_president", "Republic of Arizona", history["vice_president"]))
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
     close_seat_holder("President", "Republic of Arizona", name)
     history["president"] = None
 if (
     history.get("vice_president")
     and
     history["vice_president"]["name"] == name
 ):
     close_seat_holder("Vice President", "Republic of Arizona", name)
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
        close_seat_holder("Vice President", "Republic of Arizona", previous.get("name"))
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
    record_seat_holder(record, "Vice President", "Republic of Arizona")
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
 record_election("President", "Republic of Arizona", result)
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
# Exact territory geometry for the Arizona world (Arizona_Cities.svg): one path per city,
# 1 unit = 1 WorldBox zone (8x8 tiles), south edge at the bottom.
# This is presentation data only; election data and election logic are untouched.
SVG_VIEW_W = 64
SVG_VIEW_H = 64
CITY_SVG_PATHS = {'Nogales': 'M 28,60 L 29,60 L 29,59 L 30,59 L 30,58 L 31,58 L 31,57 L 32,57 L 33,57 L 34,57 L 34,58 L 35,58 L 35,57 L 36,57 L 36,56 L 37,56 L 38,56 L 39,56 L 40,56 L 40,57 L 41,57 L 42,57 L 43,57 L 43,56 L 44,56 L 44,55 L 44,54 L 44,53 L 44,52 L 45,52 L 45,53 L 46,53 L 47,53 L 47,54 L 48,54 L 48,55 L 49,55 L 49,56 L 50,56 L 50,57 L 49,57 L 49,58 L 50,58 L 50,59 L 50,60 L 49,60 L 49,61 L 49,62 L 48,62 L 48,63 L 48,64 L 47,64 L 46,64 L 45,64 L 44,64 L 43,64 L 42,64 L 41,64 L 40,64 L 39,64 L 38,64 L 37,64 L 36,64 L 35,64 L 34,64 L 34,63 L 33,63 L 32,63 L 31,63 L 30,63 L 30,62 L 29,62 L 29,61 L 28,61 Z', 'Teec Nos Pos': 'M 49,3 L 50,3 L 50,2 L 51,2 L 51,1 L 51,0 L 52,0 L 53,0 L 54,0 L 55,0 L 56,0 L 57,0 L 58,0 L 59,0 L 60,0 L 61,0 L 62,0 L 63,0 L 64,0 L 64,1 L 64,2 L 64,3 L 64,4 L 64,5 L 64,6 L 64,7 L 64,8 L 64,9 L 63,9 L 62,9 L 61,9 L 61,10 L 61,11 L 60,11 L 59,11 L 58,11 L 58,10 L 58,9 L 58,8 L 57,8 L 56,8 L 56,7 L 55,7 L 54,7 L 53,7 L 52,7 L 51,7 L 51,6 L 51,5 L 50,5 L 49,5 L 49,4 Z', 'Flagstaff': 'M 27,22 L 28,22 L 29,22 L 30,22 L 31,22 L 32,22 L 32,21 L 33,21 L 33,20 L 33,19 L 33,18 L 32,18 L 32,17 L 33,17 L 34,17 L 34,16 L 35,16 L 36,16 L 36,15 L 36,14 L 36,13 L 37,13 L 38,13 L 38,14 L 38,15 L 39,15 L 39,16 L 40,16 L 40,17 L 40,18 L 40,19 L 40,20 L 39,20 L 39,21 L 39,22 L 39,23 L 40,23 L 40,24 L 40,25 L 41,25 L 42,25 L 43,25 L 44,25 L 44,26 L 45,26 L 46,26 L 46,27 L 46,28 L 45,28 L 45,29 L 45,30 L 44,30 L 44,31 L 43,31 L 42,31 L 41,31 L 41,30 L 40,30 L 39,30 L 38,30 L 38,29 L 37,29 L 36,29 L 36,28 L 35,28 L 35,27 L 34,27 L 34,26 L 34,25 L 33,25 L 32,25 L 31,25 L 30,25 L 29,25 L 28,25 L 28,24 L 28,23 L 27,23 Z', 'Prescott': 'M 24,24 L 25,24 L 25,23 L 25,22 L 25,21 L 26,21 L 27,21 L 27,22 L 27,23 L 28,23 L 28,24 L 28,25 L 29,25 L 30,25 L 31,25 L 32,25 L 33,25 L 34,25 L 34,26 L 34,27 L 35,27 L 35,28 L 36,28 L 36,29 L 37,29 L 38,29 L 38,30 L 39,30 L 39,31 L 38,31 L 38,32 L 37,32 L 37,33 L 36,33 L 36,34 L 35,34 L 34,34 L 33,34 L 32,34 L 31,34 L 31,33 L 30,33 L 30,32 L 29,32 L 28,32 L 27,32 L 27,31 L 27,30 L 26,30 L 25,30 L 25,31 L 24,31 L 24,30 L 24,29 L 24,28 L 24,27 L 24,26 L 24,25 Z', 'Tucson': 'M 24,53 L 25,53 L 25,52 L 25,51 L 26,51 L 26,50 L 27,50 L 27,49 L 27,48 L 27,47 L 28,47 L 29,47 L 30,47 L 31,47 L 32,47 L 33,47 L 34,47 L 35,47 L 36,47 L 37,47 L 37,48 L 38,48 L 38,49 L 38,50 L 39,50 L 39,51 L 40,51 L 41,51 L 42,51 L 42,52 L 43,52 L 44,52 L 44,53 L 44,54 L 44,55 L 44,56 L 43,56 L 43,57 L 42,57 L 41,57 L 40,57 L 40,56 L 39,56 L 38,56 L 37,56 L 36,56 L 36,57 L 35,57 L 35,58 L 34,58 L 34,57 L 33,57 L 32,57 L 31,57 L 31,58 L 30,58 L 30,59 L 29,59 L 29,60 L 28,60 L 28,61 L 29,61 L 29,62 L 28,62 L 27,62 L 26,62 L 26,61 L 26,60 L 25,60 L 25,59 L 25,58 L 25,57 L 24,57 L 24,56 L 24,55 L 24,54 Z', 'Red Rock': 'M 54,16 L 55,16 L 56,16 L 56,15 L 57,15 L 58,15 L 58,14 L 58,13 L 58,12 L 58,11 L 59,11 L 60,11 L 61,11 L 61,10 L 61,9 L 62,9 L 63,9 L 64,9 L 64,10 L 64,11 L 64,12 L 64,13 L 64,14 L 64,15 L 64,16 L 64,17 L 64,18 L 64,19 L 64,20 L 64,21 L 64,22 L 64,23 L 64,24 L 63,24 L 62,24 L 61,24 L 60,24 L 60,23 L 60,22 L 59,22 L 58,22 L 57,22 L 56,22 L 56,21 L 56,20 L 56,19 L 55,19 L 54,19 L 54,18 L 54,17 Z', 'Willcox': 'M 47,51 L 48,51 L 48,50 L 48,49 L 49,49 L 49,48 L 49,47 L 50,47 L 50,46 L 50,45 L 51,45 L 51,44 L 51,43 L 51,42 L 50,42 L 50,41 L 50,40 L 50,39 L 51,39 L 51,40 L 52,40 L 53,40 L 54,40 L 55,40 L 55,41 L 55,42 L 55,43 L 55,44 L 55,45 L 55,46 L 56,46 L 57,46 L 57,47 L 57,48 L 57,49 L 58,49 L 58,50 L 58,51 L 59,51 L 60,51 L 61,51 L 62,51 L 63,51 L 63,52 L 63,53 L 62,53 L 61,53 L 61,54 L 61,55 L 60,55 L 59,55 L 59,54 L 58,54 L 57,54 L 56,54 L 56,55 L 56,56 L 56,57 L 55,57 L 54,57 L 53,57 L 53,56 L 52,56 L 51,56 L 50,56 L 49,56 L 49,55 L 48,55 L 48,54 L 47,54 L 47,53 L 47,52 Z', 'Sedona': 'M 36,33 L 37,33 L 37,32 L 38,32 L 38,31 L 39,31 L 39,30 L 40,30 L 41,30 L 41,31 L 42,31 L 43,31 L 44,31 L 44,30 L 45,30 L 45,31 L 46,31 L 47,31 L 47,32 L 48,32 L 49,32 L 50,32 L 50,31 L 51,31 L 51,30 L 52,30 L 52,31 L 52,32 L 52,33 L 52,34 L 52,35 L 53,35 L 53,36 L 53,37 L 52,37 L 52,38 L 52,39 L 52,40 L 51,40 L 51,39 L 50,39 L 50,40 L 50,41 L 49,41 L 48,41 L 48,40 L 48,39 L 48,38 L 47,38 L 47,37 L 46,37 L 45,37 L 45,36 L 44,36 L 43,36 L 43,35 L 42,35 L 41,35 L 40,35 L 39,35 L 38,35 L 38,34 L 37,34 L 36,34 Z', 'Kayenta': 'M 46,12 L 47,12 L 47,11 L 47,10 L 47,9 L 47,8 L 47,7 L 47,6 L 47,5 L 48,5 L 49,5 L 50,5 L 51,5 L 51,6 L 51,7 L 52,7 L 53,7 L 54,7 L 55,7 L 56,7 L 56,8 L 57,8 L 58,8 L 58,9 L 58,10 L 58,11 L 58,12 L 58,13 L 58,14 L 58,15 L 57,15 L 56,15 L 56,16 L 55,16 L 54,16 L 54,17 L 54,18 L 53,18 L 53,17 L 52,17 L 52,16 L 51,16 L 50,16 L 49,16 L 49,17 L 48,17 L 48,16 L 48,15 L 47,15 L 46,15 L 46,14 L 46,13 Z', 'Sierra Vista': 'M 48,62 L 49,62 L 49,61 L 49,60 L 50,60 L 50,59 L 50,58 L 49,58 L 49,57 L 50,57 L 50,56 L 51,56 L 52,56 L 53,56 L 53,57 L 54,57 L 55,57 L 56,57 L 56,56 L 56,55 L 56,54 L 57,54 L 58,54 L 59,54 L 59,55 L 59,56 L 58,56 L 58,57 L 58,58 L 58,59 L 58,60 L 58,61 L 59,61 L 59,62 L 60,62 L 60,63 L 60,64 L 59,64 L 58,64 L 57,64 L 56,64 L 55,64 L 54,64 L 53,64 L 52,64 L 51,64 L 50,64 L 49,64 L 48,64 L 48,63 Z', 'Phoenix': 'M 17,35 L 18,35 L 18,34 L 18,33 L 19,33 L 20,33 L 20,32 L 21,32 L 21,31 L 22,31 L 22,30 L 22,29 L 22,28 L 22,27 L 22,26 L 22,25 L 23,25 L 24,25 L 24,26 L 24,27 L 24,28 L 24,29 L 24,30 L 24,31 L 25,31 L 25,30 L 26,30 L 27,30 L 27,31 L 27,32 L 28,32 L 29,32 L 30,32 L 30,33 L 31,33 L 31,34 L 32,34 L 33,34 L 34,34 L 35,34 L 36,34 L 37,34 L 38,34 L 38,35 L 38,36 L 37,36 L 37,37 L 36,37 L 36,38 L 36,39 L 35,39 L 35,40 L 35,41 L 35,42 L 35,43 L 36,43 L 36,44 L 36,45 L 36,46 L 35,46 L 35,47 L 34,47 L 33,47 L 32,47 L 31,47 L 30,47 L 29,47 L 28,47 L 27,47 L 27,46 L 26,46 L 26,45 L 25,45 L 25,44 L 24,44 L 23,44 L 23,43 L 22,43 L 21,43 L 21,42 L 20,42 L 20,41 L 19,41 L 19,40 L 19,39 L 19,38 L 18,38 L 17,38 L 17,37 L 17,36 Z', 'Lake Havasu City': 'M 9,23 L 10,23 L 11,23 L 11,22 L 12,22 L 13,22 L 13,23 L 14,23 L 14,24 L 14,25 L 15,25 L 16,25 L 17,25 L 18,25 L 19,25 L 20,25 L 21,25 L 22,25 L 22,26 L 22,27 L 22,28 L 22,29 L 22,30 L 22,31 L 21,31 L 21,32 L 20,32 L 20,33 L 19,33 L 18,33 L 18,34 L 18,35 L 17,35 L 17,36 L 17,37 L 17,38 L 18,38 L 19,38 L 19,39 L 19,40 L 19,41 L 18,41 L 17,41 L 17,42 L 17,43 L 16,43 L 15,43 L 14,43 L 13,43 L 13,42 L 12,42 L 12,41 L 11,41 L 10,41 L 10,40 L 9,40 L 9,39 L 9,38 L 10,38 L 10,37 L 9,37 L 9,36 L 9,35 L 9,34 L 9,33 L 10,33 L 10,32 L 10,31 L 11,31 L 11,30 L 12,30 L 12,29 L 13,29 L 13,28 L 12,28 L 12,27 L 11,27 L 10,27 L 9,27 L 9,26 L 9,25 L 9,24 Z', 'Safford': 'M 55,40 L 56,40 L 56,39 L 57,39 L 58,39 L 58,38 L 57,38 L 57,37 L 58,37 L 59,37 L 60,37 L 61,37 L 62,37 L 63,37 L 64,37 L 64,38 L 64,39 L 64,40 L 64,41 L 64,42 L 64,43 L 64,44 L 64,45 L 64,46 L 64,47 L 64,48 L 64,49 L 64,50 L 63,50 L 63,51 L 62,51 L 61,51 L 60,51 L 59,51 L 58,51 L 58,50 L 58,49 L 57,49 L 57,48 L 57,47 L 57,46 L 56,46 L 55,46 L 55,45 L 55,44 L 55,43 L 55,42 L 55,41 Z', 'Bisbee': 'M 58,56 L 59,56 L 59,55 L 60,55 L 61,55 L 61,54 L 61,53 L 62,53 L 63,53 L 63,52 L 63,51 L 63,50 L 64,50 L 64,51 L 64,52 L 64,53 L 64,54 L 64,55 L 64,56 L 64,57 L 64,58 L 64,59 L 64,60 L 64,61 L 64,62 L 64,63 L 64,64 L 63,64 L 62,64 L 61,64 L 60,64 L 60,63 L 60,62 L 59,62 L 59,61 L 58,61 L 58,60 L 58,59 L 58,58 L 58,57 Z', 'Kingman': 'M 7,23 L 8,23 L 8,22 L 8,21 L 9,21 L 9,20 L 9,19 L 9,18 L 9,17 L 9,16 L 10,16 L 10,15 L 10,14 L 10,13 L 10,12 L 10,11 L 11,11 L 12,11 L 12,12 L 13,12 L 14,12 L 14,13 L 15,13 L 16,13 L 17,13 L 17,14 L 17,15 L 18,15 L 18,16 L 18,17 L 19,17 L 19,18 L 20,18 L 21,18 L 22,18 L 22,19 L 22,20 L 22,21 L 22,22 L 22,23 L 23,23 L 24,23 L 24,24 L 24,25 L 23,25 L 22,25 L 21,25 L 20,25 L 19,25 L 18,25 L 17,25 L 16,25 L 15,25 L 14,25 L 14,24 L 14,23 L 13,23 L 13,22 L 12,22 L 11,22 L 11,23 L 10,23 L 9,23 L 9,24 L 9,25 L 8,25 L 8,24 L 7,24 Z', 'Williams': 'M 17,13 L 18,13 L 19,13 L 19,12 L 20,12 L 20,11 L 20,10 L 21,10 L 21,9 L 21,8 L 22,8 L 23,8 L 24,8 L 25,8 L 25,9 L 24,9 L 24,10 L 24,11 L 25,11 L 25,12 L 25,13 L 26,13 L 27,13 L 27,14 L 27,15 L 28,15 L 28,16 L 29,16 L 30,16 L 30,17 L 31,17 L 32,17 L 32,18 L 33,18 L 33,19 L 33,20 L 33,21 L 32,21 L 32,22 L 31,22 L 30,22 L 29,22 L 28,22 L 27,22 L 27,21 L 26,21 L 25,21 L 25,22 L 25,23 L 25,24 L 24,24 L 24,23 L 23,23 L 22,23 L 22,22 L 22,21 L 22,20 L 22,19 L 22,18 L 21,18 L 20,18 L 19,18 L 19,17 L 18,17 L 18,16 L 18,15 L 17,15 L 17,14 Z', 'Saint Johns': 'M 52,34 L 53,34 L 54,34 L 55,34 L 55,33 L 56,33 L 56,32 L 57,32 L 57,31 L 58,31 L 58,30 L 58,29 L 59,29 L 59,28 L 59,27 L 60,27 L 60,26 L 60,25 L 61,25 L 62,25 L 62,26 L 63,26 L 63,25 L 64,25 L 64,26 L 64,27 L 64,28 L 64,29 L 64,30 L 64,31 L 64,32 L 64,33 L 64,34 L 64,35 L 64,36 L 64,37 L 63,37 L 62,37 L 61,37 L 60,37 L 59,37 L 58,37 L 57,37 L 57,38 L 58,38 L 58,39 L 57,39 L 56,39 L 56,40 L 55,40 L 54,40 L 53,40 L 52,40 L 52,39 L 52,38 L 52,37 L 53,37 L 53,36 L 53,35 L 52,35 Z', 'Grand Canyon Village': 'M 24,9 L 25,9 L 25,8 L 26,8 L 26,9 L 26,10 L 27,10 L 27,9 L 28,9 L 29,9 L 30,9 L 31,9 L 32,9 L 32,10 L 33,10 L 33,11 L 34,11 L 34,12 L 35,12 L 36,12 L 37,12 L 37,11 L 38,11 L 38,12 L 38,13 L 37,13 L 36,13 L 36,14 L 36,15 L 36,16 L 35,16 L 34,16 L 34,17 L 33,17 L 32,17 L 31,17 L 30,17 L 30,16 L 29,16 L 28,16 L 28,15 L 27,15 L 27,14 L 27,13 L 26,13 L 25,13 L 25,12 L 25,11 L 24,11 L 24,10 Z', 'Holbrook': 'M 51,24 L 52,24 L 52,23 L 52,22 L 52,21 L 53,21 L 53,20 L 53,19 L 53,18 L 54,18 L 54,19 L 55,19 L 56,19 L 56,20 L 56,21 L 56,22 L 57,22 L 58,22 L 59,22 L 60,22 L 60,23 L 60,24 L 61,24 L 62,24 L 63,24 L 64,24 L 64,25 L 63,25 L 63,26 L 62,26 L 62,25 L 61,25 L 60,25 L 60,26 L 60,27 L 59,27 L 59,28 L 59,29 L 58,29 L 58,30 L 58,31 L 57,31 L 57,32 L 56,32 L 56,33 L 55,33 L 55,34 L 54,34 L 53,34 L 52,34 L 52,33 L 52,32 L 52,31 L 52,30 L 52,29 L 52,28 L 53,28 L 53,27 L 53,26 L 53,25 L 52,25 L 51,25 Z', 'Yuma': 'M 4,52 L 5,52 L 5,51 L 6,51 L 7,51 L 7,50 L 8,50 L 8,51 L 9,51 L 10,51 L 11,51 L 12,51 L 13,51 L 13,52 L 14,52 L 14,51 L 15,51 L 15,50 L 16,50 L 16,51 L 17,51 L 18,51 L 18,52 L 19,52 L 20,52 L 20,53 L 21,53 L 22,53 L 23,53 L 24,53 L 24,54 L 24,55 L 24,56 L 24,57 L 25,57 L 25,58 L 25,59 L 25,60 L 26,60 L 26,61 L 26,62 L 25,62 L 24,62 L 23,62 L 23,61 L 22,61 L 21,61 L 20,61 L 19,61 L 19,60 L 18,60 L 17,60 L 17,59 L 16,59 L 16,58 L 16,57 L 15,57 L 14,57 L 14,56 L 13,56 L 12,56 L 11,56 L 10,56 L 10,55 L 9,55 L 8,55 L 7,55 L 6,55 L 5,55 L 5,54 L 4,54 L 4,53 Z', 'Parker': 'M 7,39 L 8,39 L 8,38 L 9,38 L 9,39 L 9,40 L 10,40 L 10,41 L 11,41 L 12,41 L 12,42 L 13,42 L 13,43 L 14,43 L 15,43 L 16,43 L 17,43 L 17,44 L 17,45 L 16,45 L 16,46 L 16,47 L 16,48 L 16,49 L 16,50 L 15,50 L 15,51 L 14,51 L 14,52 L 13,52 L 13,51 L 12,51 L 11,51 L 10,51 L 9,51 L 8,51 L 8,50 L 9,50 L 9,49 L 10,49 L 10,48 L 9,48 L 8,48 L 8,47 L 7,47 L 7,46 L 7,45 L 7,44 L 8,44 L 8,43 L 8,42 L 8,41 L 7,41 L 7,40 Z', 'Winslow': 'M 45,28 L 46,28 L 46,27 L 46,26 L 46,25 L 47,25 L 48,25 L 48,24 L 48,23 L 49,23 L 49,22 L 49,21 L 49,20 L 49,19 L 49,18 L 49,17 L 49,16 L 50,16 L 51,16 L 52,16 L 52,17 L 53,17 L 53,18 L 53,19 L 53,20 L 53,21 L 52,21 L 52,22 L 52,23 L 52,24 L 51,24 L 51,25 L 52,25 L 53,25 L 53,26 L 53,27 L 53,28 L 52,28 L 52,29 L 52,30 L 51,30 L 51,31 L 50,31 L 50,32 L 49,32 L 48,32 L 47,32 L 47,31 L 46,31 L 45,31 L 45,30 L 45,29 Z', 'Bullhead City': 'M 4,10 L 5,10 L 6,10 L 6,9 L 7,9 L 8,9 L 8,10 L 9,10 L 10,10 L 10,11 L 10,12 L 10,13 L 10,14 L 10,15 L 10,16 L 9,16 L 9,17 L 9,18 L 9,19 L 9,20 L 9,21 L 8,21 L 8,22 L 8,23 L 7,23 L 7,22 L 7,21 L 6,21 L 6,20 L 5,20 L 5,19 L 4,19 L 4,18 L 4,17 L 4,16 L 4,15 L 4,14 L 4,13 L 4,12 L 4,11 Z', 'Page': 'M 38,10 L 39,10 L 40,10 L 41,10 L 41,9 L 41,8 L 42,8 L 42,7 L 42,6 L 42,5 L 43,5 L 44,5 L 44,4 L 45,4 L 45,3 L 45,2 L 45,1 L 46,1 L 46,0 L 47,0 L 48,0 L 49,0 L 50,0 L 51,0 L 51,1 L 51,2 L 50,2 L 50,3 L 49,3 L 49,4 L 49,5 L 48,5 L 47,5 L 47,6 L 47,7 L 47,8 L 47,9 L 47,10 L 47,11 L 47,12 L 46,12 L 46,13 L 46,14 L 45,14 L 45,15 L 44,15 L 43,15 L 42,15 L 41,15 L 40,15 L 39,15 L 38,15 L 38,14 L 38,13 L 38,12 L 38,11 Z', 'Tuba City': 'M 39,15 L 40,15 L 41,15 L 42,15 L 43,15 L 44,15 L 45,15 L 45,14 L 46,14 L 46,15 L 47,15 L 48,15 L 48,16 L 48,17 L 49,17 L 49,18 L 49,19 L 49,20 L 49,21 L 49,22 L 49,23 L 48,23 L 48,24 L 48,25 L 47,25 L 46,25 L 46,26 L 45,26 L 44,26 L 44,25 L 43,25 L 42,25 L 41,25 L 40,25 L 40,24 L 40,23 L 39,23 L 39,22 L 39,21 L 39,20 L 40,20 L 40,19 L 40,18 L 40,17 L 40,16 L 39,16 Z', 'Quartzsite': 'M 16,45 L 17,45 L 17,44 L 17,43 L 17,42 L 17,41 L 18,41 L 19,41 L 20,41 L 20,42 L 21,42 L 21,43 L 22,43 L 23,43 L 23,44 L 24,44 L 25,44 L 25,45 L 26,45 L 26,46 L 27,46 L 27,47 L 27,48 L 27,49 L 27,50 L 26,50 L 26,51 L 25,51 L 25,52 L 25,53 L 24,53 L 23,53 L 22,53 L 21,53 L 20,53 L 20,52 L 19,52 L 18,52 L 18,51 L 17,51 L 16,51 L 16,50 L 16,49 L 16,48 L 16,47 L 16,46 Z', 'Littlefield': 'M 7,0 L 8,0 L 9,0 L 10,0 L 11,0 L 12,0 L 13,0 L 14,0 L 15,0 L 16,0 L 16,1 L 16,2 L 16,3 L 17,3 L 18,3 L 18,4 L 18,5 L 18,6 L 19,6 L 19,7 L 20,7 L 20,8 L 21,8 L 21,9 L 21,10 L 20,10 L 20,11 L 20,12 L 19,12 L 19,13 L 18,13 L 17,13 L 16,13 L 15,13 L 14,13 L 14,12 L 13,12 L 12,12 L 12,11 L 11,11 L 10,11 L 10,10 L 9,10 L 8,10 L 8,9 L 8,8 L 8,7 L 8,6 L 8,5 L 8,4 L 8,3 L 8,2 L 7,2 L 7,1 Z', 'Havasupai': 'M 30,5 L 31,5 L 32,5 L 33,5 L 33,4 L 34,4 L 34,3 L 34,2 L 34,1 L 33,1 L 33,0 L 34,0 L 35,0 L 36,0 L 37,0 L 38,0 L 39,0 L 40,0 L 41,0 L 42,0 L 43,0 L 44,0 L 45,0 L 45,1 L 45,2 L 45,3 L 45,4 L 44,4 L 44,5 L 43,5 L 42,5 L 42,6 L 42,7 L 42,8 L 41,8 L 41,9 L 41,10 L 40,10 L 39,10 L 38,10 L 38,11 L 37,11 L 37,12 L 36,12 L 35,12 L 34,12 L 34,11 L 33,11 L 33,10 L 32,10 L 32,9 L 31,9 L 30,9 L 30,8 L 30,7 L 30,6 Z', 'Fredonia': 'M 16,0 L 17,0 L 18,0 L 19,0 L 20,0 L 21,0 L 22,0 L 23,0 L 24,0 L 25,0 L 26,0 L 27,0 L 28,0 L 29,0 L 30,0 L 31,0 L 32,0 L 33,0 L 33,1 L 34,1 L 34,2 L 34,3 L 34,4 L 33,4 L 33,5 L 32,5 L 31,5 L 30,5 L 30,6 L 30,7 L 30,8 L 30,9 L 29,9 L 28,9 L 27,9 L 27,10 L 26,10 L 26,9 L 26,8 L 25,8 L 24,8 L 23,8 L 22,8 L 21,8 L 20,8 L 20,7 L 19,7 L 19,6 L 18,6 L 18,5 L 18,4 L 18,3 L 17,3 L 16,3 L 16,2 L 16,1 Z', 'Mesa': 'M 35,39 L 36,39 L 36,38 L 36,37 L 37,37 L 37,36 L 38,36 L 38,35 L 39,35 L 40,35 L 41,35 L 42,35 L 43,35 L 43,36 L 44,36 L 45,36 L 45,37 L 46,37 L 47,37 L 47,38 L 48,38 L 48,39 L 48,40 L 48,41 L 49,41 L 50,41 L 50,42 L 51,42 L 51,43 L 51,44 L 51,45 L 50,45 L 50,46 L 50,47 L 49,47 L 49,48 L 49,49 L 48,49 L 48,50 L 48,51 L 47,51 L 47,52 L 47,53 L 46,53 L 45,53 L 45,52 L 44,52 L 43,52 L 42,52 L 42,51 L 41,51 L 40,51 L 39,51 L 39,50 L 38,50 L 38,49 L 38,48 L 37,48 L 37,47 L 36,47 L 35,47 L 35,46 L 36,46 L 36,45 L 36,44 L 36,43 L 35,43 L 35,42 L 35,41 L 35,40 Z'}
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
    """Generate an SVG containing the Arizona city map and representative results only."""
    output_file = "arizona_election_map_" + str(current_year) + ".svg"
    scale = 7.0
    width = 1800
    height = int(85 + SVG_VIEW_H * scale + 40)
    svg_parts = []
    svg_parts.append('<?xml version="1.0" encoding="UTF-8"?>')
    svg_parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
    )
    svg_parts.append('<title>Republic of Arizona Representative Election Map</title>')
    svg_parts.append(f'<rect width="{width}" height="{height}" fill="white"/>')
    svg_parts.append(
        '<text x="30" y="38" font-family="Arial" font-size="24" '
        'font-weight="bold">REPUBLIC OF ARIZONA</text>'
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
    """The Arizona world has no baked property registry yet, so there is nothing to update."""
    return
history = None
current_year = STARTING_YEAR
def main(mode=None):
 global CANDIDATES_USED_THIS_YEAR, history, current_year, HISTORY_FILE
 if mode is None:
     parser = argparse.ArgumentParser(
         description="Republic of Arizona election simulator"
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
         help="Path to Arizona.json.",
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
     "REPUBLIC OF ARIZONA ELECTION"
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

CITY_CULTURE_WEIGHTS = {'Nogales': {'Hispanic': 672, 'English': 18}, 'Teec Nos Pos': {'Navajo': 430, 'English': 13, 'Hispanic': 4}, 'Flagstaff': {'Navajo': 288, 'English': 157, 'Hispanic': 25}, 'Prescott': {'English': 425, 'Hispanic': 24, 'Navajo': 30}, 'Tucson': {'Hispanic': 778, 'English': 43}, 'Red Rock': {'Navajo': 457, 'Hispanic': 3, 'English': 2}, 'Willcox': {'Hispanic': 119, 'Navajo': 55, 'English': 247}, 'Sedona': {'Hispanic': 110, 'English': 282, 'Navajo': 29}, 'Kayenta': {'Navajo': 456, 'English': 9, 'Hispanic': 9}, 'Sierra Vista': {'Hispanic': 298, 'Navajo': 1, 'English': 9}, 'Phoenix': {'Hispanic': 174, 'English': 748, 'Navajo': 14}, 'Lake Havasu City': {'English': 710, 'Navajo': 18, 'Hispanic': 26}, 'Safford': {'Hispanic': 217, 'English': 153, 'Navajo': 5}, 'Bisbee': {'Hispanic': 232}, 'Kingman': {'English': 576, 'Hispanic': 9, 'Navajo': 1}, 'Williams': {'English': 526, 'Hispanic': 4, 'Navajo': 15}, 'Saint Johns': {'Hispanic': 383, 'Navajo': 6, 'English': 30}, 'Grand Canyon Village': {'English': 254, 'Navajo': 1}, 'Holbrook': {'Hispanic': 283, 'Navajo': 77, 'English': 40}, 'Yuma': {'Hispanic': 424, 'English': 57}, 'Parker': {'Hispanic': 65, 'English': 217, 'Navajo': 2}, 'Winslow': {'Hispanic': 77, 'English': 181, 'Navajo': 107}, 'Bullhead City': {'English': 184, 'Hispanic': 1}, 'Page': {'Navajo': 332, 'English': 4, 'Hispanic': 1}, 'Tuba City': {'Navajo': 385, 'English': 81, 'Hispanic': 27}, 'Quartzsite': {'Hispanic': 88, 'English': 210, 'Navajo': 1}, 'Littlefield': {'English': 425, 'Navajo': 13, 'Hispanic': 6}, 'Havasupai': {'Navajo': 319, 'English': 46, 'Hispanic': 12}, 'Fredonia': {'English': 383, 'Navajo': 49, 'Hispanic': 27}, 'Mesa': {'English': 487, 'Hispanic': 236, 'Navajo': 6}}
CULTURAL_NAME_POOLS = {'Navajo': (['Ahéhee', 'Ashkii', 'Ashkii', 'Ashkii', 'Atsidi', 'Atsá', 'Baał', 'Bitahnii', 'Biyáázh', 'Béésh', 'Chil', 'Dibé', 'Dineé', 'Doli', 'Doliil', 'Doliin', 'Hashké', 'Hastiin', 'Hózhó', 'Hózhóní', 'Ké', 'Naatáanii', 'Naayéé', 'Naazbah', 'Nizhóní', 'Shash', 'Tó', 'Tółłááh', 'Tłoh', 'Tłízí', 'Tłízíł', 'Yazzie', 'Yáátééh'], ['Ahéhee', 'Asdzáá', 'Asdzáá', 'Asdzáá', 'Ashkii', 'Ashkii', 'Atsidi', 'Atsá', 'Ałtsíís', 'Baał', 'Bitahnii', 'Biyáázh', 'Béésh', 'Chil', 'Dibé', 'Doli', 'Doli', 'Doliil', 'Hashké', 'Hastiin', 'Hózhó', 'Hózhóní', 'Ké', 'Naatáanii', 'Naayéé', 'Naazbah', 'Nizhóní', 'Nizhóní', 'Shash', 'Tó', 'Tłah', 'Tłoh', 'Yazzie', 'Yáátééh'], ['Atcitty', 'Bahe', 'Begay', 'Begay', 'Ben', 'Benally', 'Billie', 'Bitsui', 'Bitsuie', 'Black', 'Brown', 'Chee', 'Clark', 'Curley', 'Denetdale', 'Descheenie', 'Draper', 'Etsitty', 'Francis', 'Gorman', 'Graymountain', 'Hatathlie', 'Hosteen', 'James', 'Joe', 'John', 'Largo', 'Lee', 'Lizer', 'Manuelito', 'Mitchell', 'Nakai', 'Nez', 'Nez', 'Peshlakai', 'Platero', 'Shirley', 'Slim', 'Smith', 'Tallsalt', 'Thomas', 'Todacheenie', 'Tom', 'Tsinajinnie', 'Tso', 'Tsoodzil', 'Tsosie', 'White', 'Willie', 'Wilson', 'Yazzie']), 'English': (['Aaron', 'Adam', 'Adrian', 'Alexander', 'Andrew', 'Andrew', 'Anthony', 'Arthur', 'Austin', 'Benjamin', 'Bennett', 'Blake', 'Brandon', 'Brian', 'Caleb', 'Cameron', 'Charles', 'Charles', 'Charles', 'Chase', 'Christian', 'Christopher', 'Cole', 'Colin', 'Connor', 'Cooper', 'Daniel', 'David', 'Dominic', 'Dylan', 'Edward', 'Edward', 'Elijah', 'Eric', 'Ethan', 'Ethan', 'Evan', 'Frederick', 'Gabriel', 'Gavin', 'George', 'Grant', 'Harry', 'Henry', 'Hudson', 'Isaac', 'Jack', 'Jackson', 'Jacob', 'James', 'Jason', 'John', 'Jonathan', 'Jordan', 'Joseph', 'Joshua', 'Julian', 'Justin', 'Kevin', 'Kyle', 'Leo', 'Liam', 'Lincoln', 'Logan', 'Lucas', 'Luke', 'Marcus', 'Mason', 'Matthew', 'Maxwell', 'Michael', 'Miles', 'Nathan', 'Nathaniel', 'Nicholas', 'Noah', 'Oliver', 'Owen', 'Parker', 'Patrick', 'Peter', 'Robert', 'Ryan', 'Samuel', 'Scott', 'Sean', 'Sebastian', 'Simon', 'Steven', 'Theodore', 'Thomas', 'Thomas', 'Trevor', 'Tyler', 'Vincent', 'Wesley', 'Wesley', 'William', 'Wyatt', 'Zachary'], ['Abigail', 'Addison', 'Alexandra', 'Alice', 'Allison', 'Allison', 'Amanda', 'Amelia', 'Anna', 'Ashley', 'Audrey', 'Audrey', 'Ava', 'Avery', 'Brittany', 'Brooke', 'Caroline', 'Caroline', 'Charlotte', 'Chloe', 'Claire', 'Clara', 'Clara', 'Cora', 'Eleanor', 'Elena', 'Elizabeth', 'Ella', 'Ellie', 'Emily', 'Emma', 'Eva', 'Evelyn', 'Faith', 'Grace', 'Hailey', 'Hannah', 'Harper', 'Hazel', 'Isabella', 'Isabelle', 'Ivy', 'Jennifer', 'Jessica', 'Josephine', 'Julia', 'Julia', 'Katherine', 'Katherine', 'Kayla', 'Kimberly', 'Lauren', 'Leah', 'Lily', 'Lucy', 'Lydia', 'Lydia', 'Madeline', 'Madeline', 'Madison', 'Margaret', 'Mary', 'Maya', 'Megan', 'Melissa', 'Mia', 'Morgan', 'Naomi', 'Natalie', 'Natalie', 'Nicole', 'Nora', 'Olivia', 'Paige', 'Peyton', 'Quinn', 'Rachel', 'Rebecca', 'Riley', 'Rose', 'Ruby', 'Sadie', 'Samantha', 'Sarah', 'Sarah', 'Scarlett', 'Sophia', 'Sophie', 'Stella', 'Stephanie', 'Sydney', 'Taylor', 'Victoria', 'Victoria', 'Violet', 'Vivian', 'Willow', 'Zoe'], ['Adams', 'Alexander', 'Allen', 'Anderson', 'Bailey', 'Baker', 'Barnes', 'Bell', 'Bennett', 'Brooks', 'Brown', 'Bryant', 'Butler', 'Campbell', 'Carter', 'Clark', 'Cole', 'Coleman', 'Collins', 'Cook', 'Cooper', 'Cox', 'Davis', 'Diaz', 'Edwards', 'Evans', 'Flores', 'Ford', 'Foster', 'Gonzales', 'Graham', 'Gray', 'Green', 'Griffin', 'Hall', 'Hamilton', 'Harris', 'Hayes', 'Henderson', 'Hill', 'Howard', 'Hughes', 'Jackson', 'James', 'Jenkins', 'Johnson', 'Jones', 'Kelly', 'King', 'Lee', 'Lewis', 'Long', 'Martin', 'Miller', 'Mitchell', 'Moore', 'Morgan', 'Morris', 'Murphy', 'Myers', 'Nelson', 'Parker', 'Patterson', 'Perry', 'Peterson', 'Phillips', 'Powell', 'Price', 'Reed', 'Richardson', 'Rivera', 'Roberts', 'Robinson', 'Rogers', 'Ross', 'Russell', 'Sanchez', 'Sanders', 'Scott', 'Simmons', 'Smith', 'Stewart', 'Sullivan', 'Taylor', 'Thomas', 'Thompson', 'Torres', 'Turner', 'Walker', 'Wallace', 'Ward', 'Washington', 'Watson', 'White', 'Williams', 'Wilson', 'Wood', 'Woods', 'Wright', 'Young']), 'Hispanic': (['Aarón', 'Abraham', 'Adolfo', 'Adrián', 'Agustín', 'Alan', 'Alberto', 'Alejandro', 'Alexis', 'Alonso', 'Andrés', 'Antonio', 'Armando', 'Arturo', 'Axel', 'Benjamín', 'Bruno', 'Carlos', 'Cristian', 'Cristóbal', 'César', 'Damián', 'Daniel', 'Diego', 'Eduardo', 'Elías', 'Emiliano', 'Emilio', 'Enrique', 'Ernesto', 'Esteban', 'Ezequiel', 'Fabián', 'Felipe', 'Fernando', 'Francisco', 'Gabriel', 'Gael', 'Gerardo', 'Gonzalo', 'Guillermo', 'Gustavo', 'Humberto', 'Héctor', 'Ignacio', 'Isaac', 'Iván', 'Jaime', 'Javier', 'Jesús', 'Joaquín', 'Jonathan', 'Jorge', 'Josué', 'José', 'Juan', 'Julián', 'Kevin', 'Leonardo', 'Leonel', 'Luciano', 'Luis', 'Manuel', 'Marcos', 'Mario', 'Martín', 'Mateo', 'Matías', 'Mauricio', 'Mauricio', 'Maximiliano', 'Miguel', 'Moisés', 'Nicolás', 'Octavio', 'Rafael', 'Ramiro', 'Raúl', 'René', 'Ricardo', 'Roberto', 'Rodrigo', 'Rubén', 'Salvador', 'Samuel', 'Santiago', 'Saúl', 'Sebastián', 'Sergio', 'Simón', 'Tomás', 'Valentín', 'Vicente', 'Víctor', 'Ángel', 'Óscar'], ['Abril', 'Adriana', 'Alejandra', 'Alicia', 'Alma', 'Alondra', 'Ana', 'Andrea', 'Angélica', 'Antonella', 'Araceli', 'Ashley', 'Aylin', 'Beatriz', 'Blanca', 'Brenda', 'Camila', 'Carmen', 'Carolina', 'Catalina', 'Celeste', 'Citlali', 'Claudia', 'Consuelo', 'Daniela', 'Diana', 'Dulce', 'Elena', 'Elisa', 'Emilia', 'Esmeralda', 'Esperanza', 'Estefanía', 'Fabiola', 'Fernanda', 'Frida', 'Gabriela', 'Guadalupe', 'Inés', 'Isabel', 'Itzel', 'Jimena', 'Josefina', 'Juliana', 'Julieta', 'Karina', 'Karla', 'Kimberly', 'Laura', 'Leslie', 'Leticia', 'Leticia', 'Lorena', 'Lourdes', 'Lucía', 'Manuela', 'Margarita', 'Mariana', 'Marisol', 'María', 'Mayra', 'Melissa', 'Michelle', 'Montserrat', 'Mía', 'Mónica', 'Natalia', 'Nayeli', 'Paloma', 'Paola', 'Patricia', 'Paulina', 'Perla', 'Regina', 'Renata', 'Rocío', 'Rosa', 'Sara', 'Silvia', 'Sofía', 'Susana', 'Susana', 'Teresa', 'Valentina', 'Valeria', 'Vanessa', 'Verónica', 'Victoria', 'Violeta', 'Ximena', 'Xochitl', 'Yaretzi', 'Yesenia', 'Zoe'], ['Acosta', 'Aguilar', 'Bautista', 'Bravo', 'Cabrera', 'Camacho', 'Campos', 'Carrillo', 'Castañeda', 'Castillo', 'Castro', 'Cervantes', 'Chávez', 'Contreras', 'Cruz', 'Cárdenas', 'Delgado', 'Domínguez', 'Duarte', 'Díaz', 'Espinoza', 'Estrada', 'Flores', 'Fuentes', 'García', 'González', 'Guerrero', 'Gutiérrez', 'Gómez', 'Hernández', 'Herrera', 'Jiménez', 'León', 'Luna', 'López', 'Maldonado', 'Martínez', 'Medina', 'Mejía', 'Mendoza', 'Mercado', 'Miranda', 'Molina', 'Montoya', 'Morales', 'Moreno', 'Muñoz', 'Márquez', 'Méndez', 'Navarro', 'Nieto', 'Orozco', 'Ortega', 'Ortiz', 'Pacheco', 'Pérez', 'Ramos', 'Ramírez', 'Reyes', 'Rivera', 'Rodríguez', 'Rojas', 'Romero', 'Rosales', 'Salazar', 'Salinas', 'Sandoval', 'Santos', 'Serrano', 'Silva', 'Solís', 'Soto', 'Sánchez', 'Tapia', 'Torres', 'Treviño', 'Valdez', 'Valenzuela', 'Vargas', 'Vega', 'Velázquez', 'Villalobos', 'Villanueva', 'Vásquez', 'Zamora', 'Zúñiga', 'Álvarez', 'Ávila'])}
