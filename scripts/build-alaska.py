"""Build Alaska using the shared WorldBox asset generator and Python engine."""
import pathlib
import runpy

# Fictional city voting preferences; never presented as official local results.
LEANS = {'St. Michael':40,'Nome':48,'Bethel':35,'Ketchikan':55,'Utqiagvik':40,
    'Sitka':45,'Juneau':35,'Bettles':60,'Noatak':40,'Tok':70,'Whittier':50,
    'Dillingham':45,'Candle':55,'Kobuk':40,'Cape Espenberg':45,'Delta Junction':75,
    'York':55,'Galena':45,'Wasilla':70,'Fort Yukon':40,'Talkeetna':50,
    'Lake Minchumina':65,'Prudhoe Bay':75,'Anchorage':50,'Lime Village':40,
    'Willow':70,'Tanana':45,'Gordon':50,'Fairbanks':55,'Port Heiden':45,
    'Kodiak':55,'Cold Bay':60,'Gambell':35}
runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
    'WORLD_NAME':'Alaska','LEANS_OVERRIDE':LEANS,
    'REFERENCE':(.1231,.2396,.6373,.76,.85,[
        {'date':'2024-10-03','url':'https://ballot-access.org/2024/10/03/new-alaska-registration-data-6/',
         'note':'Secondary report of Alaska Elections registration tally; Other combines nonpartisan, undeclared and minor-party voters.'}])})