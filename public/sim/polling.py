"""Independent simulated opinion surveys, never a replay of election-day RNG."""
import math
import random


def sample_poll(democratic_support, sample_size, seed, undecided_share=.10):
    if not 0 <= democratic_support <= 1 or sample_size < 1 or not 0 <= undecided_share <= 1:
        raise ValueError('Invalid poll support or sample size')
    rng = random.Random(seed)
    democratic_responses = 0
    undecided_responses = 0
    for _ in range(sample_size):
        response = rng.random()
        if response < undecided_share:
            undecided_responses += 1
        elif response < undecided_share + (1-undecided_share)*democratic_support:
            democratic_responses += 1
    democratic = round(democratic_responses * 100 / sample_size, 1)
    undecided = round(undecided_responses * 100 / sample_size, 1)
    # Conservative 95% sampling error for a proportion (worst case p = .5).
    moe = round(1.96 * math.sqrt(.25 / sample_size) * 100, 1)
    return {'democratic_percent': democratic, 'republican_percent': round(100-democratic-undecided, 1),
            'undecided_percent': undecided,
            'margin_of_error': moe, 'sample_size': sample_size, 'confidence_level': 95}