import pandas as pd


class Visualizer:

    def __init__(self, data):
        df = pd.DataFrame(data)
        self.dataframe = df

    def show_df(self, unique_ip=False):
     if unique_ip:
        return self.dataframe.drop_duplicates("ip")
     return self.dataframe


    def show_ranking(self):
        df_rank = self.dataframe[self.dataframe["status"] == "FAILED"].groupby("ip").size()
        return df_rank
    
    def show_linechart(self):
        df = self.dataframe
        df_failed = df[df["status"] == "FAILED"]

        return (df_failed.set_index("timestamp").resample("1h").size())

   



"""
Beschreibung 
:param 
:return 
"""

"""
Anzahl fehlgeschlagener Logins pro Stunde mit Failed password
"""
