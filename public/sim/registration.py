"""Transparent local affiliation estimates; never measured WorldBox demographics."""
import copy
import hashlib
import math

NO_PARTY_ROLLS = {'indiana', 'texas', 'north-dakota', 'south-carolina', 'tennessee', 'vermont', 'michigan', 'georgia'}
WYOMING_REFERENCE = {
    'date': '2026-11-03', 'Democrat': 31672, 'Republican': 218999, 'Other': 30548, 'total': 281219,
    'url': 'https://sos.wyo.gov/Elections/Docs/VRStats/2026/26Nov3_GeneralElection_VR_Stats.pdf',
}


def city_estimates(sim, world_id):
    from fictional_patterns import city_estimates as fictional_estimates
    return fictional_estimates(sim, world_id)


def install(sim, world_id):
    if world_id == 'norcal':
        return
    sim.CITY_DATA, sim.REGISTRATION_MODEL = city_estimates(sim, world_id)
    original = sim.ensure_ideology_data
    def ensure(history):
        original(history)
        history.pop('city_voting_references', None)
        history['city_pvi'] = sim.CITY_PVI_REFERENCE
        history['city_registration'] = sim.CITY_DATA
        history['registration_model'] = sim.REGISTRATION_MODEL
    sim.ensure_ideology_data = ensure
    def voters(city):
        row = sim.CITY_DATA[sim.CITY_TO_STATE[city]][city]
        return {'population': row['population'], 'registered_democrats': row['election_democrats'],
                'registered_republicans': row['election_republicans'], 'independents': row['election_independents']}
    sim.create_registered_voters = voters