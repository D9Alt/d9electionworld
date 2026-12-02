"""Independent simulated opinion surveys, never a replay of election-day RNG."""
import math
import random


def sample_poll(democratic_support, sample_size, seed):
    if not 0 <= democratic_support <= 1 or sample_size < 1:
        raise ValueError('Invalid poll support or sample size')
    rng = random.Random(seed)
    responses = sum(rng.random() < democratic_support for _ in range(sample_size))
    democratic = round(responses * 100 / sample_size, 1)
    # Conservative 95% sampling error for a proportion (worst case p = .5).
    moe = round(1.96 * math.sqrt(.25 / sample_size) * 100, 1)
    return {'democratic_percent': democratic, 'republican_percent': round(100-democratic, 1),
            'margin_of_error': moe, 'sample_size': sample_size, 'confidence_level': 95}