import pandas as pd


class Visualizer:

    def __init__(self, data):
        df = pd.DataFrame(data)
        self.dataframe = df

    def show_df(self):
        return self.dataframe

    def show_ranking(self):
        df_rank = self.dataframe[self.dataframe["status"] == "FAILED"].groupby("ip").size()
        return df_rank

    def show_linechart(self):
        df_failed = self.dataframe[self.dataframe["status"] == "failed"]
        x = pd.to_datetime(df_failed["timestamp"]).dt.hour
        y = df_failed.count()
        ip = self.dataframe[self.dataframe["status"] == "FAILED"].groupby("ip").size()

        return {"x": x,
                "y": y,
                "ip": ip}

    def show_report(self):
        return (f"Most failed Logins were performed by the IP: \n"
                f"Number of successful Login: "
                f"\nThreat-lvl: \n"
                f"Our suggestion 👉 ")



"""
Beschreibung 
:param 
:return 
"""

"""
Anzahl fehlgeschlagener Logins pro Stunde mit Failed password
"""
