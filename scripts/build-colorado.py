"""Generate Colorado from the uploaded WorldBox cities and living human actors."""
import pathlib
import runpy

# Assigned Republican voting-preference estimates, separate from registration.
LEANS = {
    'Denver': 18, 'Castle Rock': 62, 'Greeley': 55, 'Colorado Springs': 58,
    'Fort Collins': 38, 'Aurora': 32, 'Fort Morgan': 68, 'Strasburg': 68,
    'Estes Park': 45, 'Limon': 72, 'Boulder': 18, 'Breckenridge': 38,
    'Thornton': 40, 'Longmont': 38, 'Cimarron Hills': 55, 'Leadville': 38,
    'Vail': 35, 'Steamboat Springs': 35, 'Gypsum': 50, 'Craig': 70,
    'Silverthorne': 38, 'Cañon City': 62, 'Pueblo': 45, 'La Junta': 58,
    'Rifle': 65, 'Aspen': 25, 'Springfield': 72, 'Grand Junction': 60,
    'Durango': 38, 'Lamar': 68, 'Cortez': 55, 'Telluride': 28,
}

if __name__ == '__main__':
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME': 'Colorado',
        'WORLD_ID': 'colorado',
        'LEANS_OVERRIDE': LEANS,
        'REFERENCE': (.27, .25, .48, .80, .86, [{
            'note': 'Assigned Colorado game affiliation assumptions, not official registration counts. Local affiliation is smoothed and separate from voting preference.'
        }]),
    })
