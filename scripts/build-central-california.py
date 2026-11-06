"""Generate the user's Central California world without replacing legacy NorCal."""
import pathlib
import runpy

LEANS = {'San Francisco':15,'Sausalito':20,'Redwood City':25,'Napa':35,'Sacramento':30,
    'Vallejo':25,'Lodi':55,'Santa Rosa':30,'Placerville':60,'Martinez':35,'Livermore':40,
    'Jackson':65,'San Jose':25,'South Lake Tahoe':40,'Oakland':15,'Modesto':50,'Gilroy':40,
    'Stockton':40,'Monterey':30,'Markleeville':45,'Turlock':55,'Merced':45,'King City':40,
    'Hanford':60,'Mammoth Lakes':40,'Fresno':45,'Visalia':60,'Bridgeport':60,'Bishop':55,
    'Sonora':65,'Lee Vining Island':45,'Angels Camp':65,'Mariposa':65,'Madera':55,
    'Woodland':35,'Hollister':40,'Santa Cruz':20}

if __name__ == '__main__':
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME':'CentralCalifornia','WORLD_ID':'central-california','LEANS_OVERRIDE':LEANS,
        'REFERENCE':(.46,.25,.29,.78,.85,[{'note':'Assigned California game affiliation assumptions, not official city rolls. Local affiliation and voting preferences are separately estimated.'}])})