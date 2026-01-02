import pandas as pd


class Visualizer:

    def __init__(self, data):
        df = pd.DataFrame(data)
        self.test = df

    def get_test(self):
        return self.test


"""
Beschreibung 

:param 
:return 
"""

# Beispiel Eingabe -> Beispiel Ausgabe (Bilder mit Generator(Mathplot/Seaborn) oder Streamlit Optionen)

"""
Anzahl fehlgeschlagener Logins pro Stunde
Failed password
Authentication failure
Connection errors -> verdächtig 
IP Ranking die man blocken sollte + Max Versuche von IP
Metrik zur Beurteilung wie stark die Gefahr ist 
Am Ende kurzer Report was man tun sollte + Einstufung der Gefahr 
"""
