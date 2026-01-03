import pandas as pd


class Visualizer:

    def __init__(self, data):
        df = pd.DataFrame(data)
        self.dataframe = df

    def show_df(self):
        return self.dataframe

    def show_ranking(self):
        df_rank = self.dataframe[self.dataframe["Status"] == "failed"].groupby("IP").size()
        return df_rank

    def show_linechart(self):
        df_failed = self.dataframe[self.dataframe["Status"] == "failed"]
        df_failed = pd.to_datetime(df_failed["Zeit"]).dt.hour
        df = df_failed
        return df

    def show_report(self):
        return (f"Most failed Logins were performed by the IP : \n "
                f"Number of successful Login : "
                f"\nThreat-lvl : \n"
                f"Our suggestion 👉 ")


"""
Beschreibung 
:param 
:return 
"""

"""
Anzahl fehlgeschlagener Logins pro Stunde mit Failed password
Metrik zur Beurteilung wie stark die Gefahr ist 
Am Ende kurzer Report was man tun sollte + Einstufung der Gefahr 
Menü für ein paar Parameter (Grenzwerte wie Zeit/Fehlversuche)
"""
