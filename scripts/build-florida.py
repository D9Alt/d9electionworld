"""Build Florida using the shared WorldBox generator and original Python engine."""
import pathlib
import runpy

# Assigned game voting preferences, not official city results or registration.
LEANS = {'Ferry Pass':60,'Hialeah':65,'Miami':50,'Pensacola':50,
    'Fort Lauderdale':35,'Navarre':75,'Miramar':35,'Crestview':80,'Naples':70,
    'Wright':65,'Boca Raton':50,'Panama City':70,'Fort Myers':55,'Homestead':55,
    'Chipley':80,'Port Saint Joe':70,'Lehigh Acres':55,'Tallahassee':30,
    'Venice':65,'West Palm Beach':40,'Crawfordville':75,'Sarasota':50,'Perry':75,
    'Port Saint Lucie':55,'Madison':55,'Tampa':40,'Lake City':75,'Lakeland':60,
    'Saint Petersburg':40,'Cross City':85,'Clearwater':50,'Saint Augustine':55,
    'Palm Coast':65,'Jacksonville':50,'Daytona Beach':45,'Orlando':35,
    'Key West':40,'Gainesville':25,'Ocala':65,'Spring Hill':65,'Big Pine Key':60,
    'Winter Haven':55,'Titusville':65,'Melbourne':60,'Key Largo':60,
    'Miami Beach':45,'Palm Beach':65,'Cape Canaveral':55}

if __name__ == '__main__':
    runpy.run_path(str(pathlib.Path(__file__).with_name('build-louisiana.py')), init_globals={
        'WORLD_NAME':'Florida','LEANS_OVERRIDE':LEANS,
        'REFERENCE':(.3133,.3961,.2906,.79,.85,[
            {'date':'2025-01-31','url':'https://www.newsserviceflorida.com/latest/briefs/gop-registration-edge-grows-in-january/article_8e46d422-ea35-11ef-a2cf-0303a83548a6.html',
             'note':'Reported Florida Division of Elections active registration totals; Other combines no party affiliation and minor parties.'},
            {'url':'https://dos.fl.gov/elections/data-statistics/voter-registration-statistics/voter-registration-reports/voter-registration-by-party-affiliation',
             'note':'Official registration reporting page.'}])})