import pandas as pd


class Visualizer:
    """ Verarbeitung der Daten in verschiedenen Darstellungsformen für die Streamlit Oberfläche """

    def __init__(self, data):
        """ Konstruktor überführt formatierte Log Daten in ein Dateframe """
        df = pd.DataFrame(data)
        self.dataframe = df

    def show_df(self, unique_ip=False):
        """
        Args:
            unique_ip: bool bzw. ein Flag für das filtern der Duplikate

        Returns:
            dataframe ggf. ohne Duplikate
        """
        if unique_ip:
            return self.dataframe.drop_duplicates("ip")
        return self.dataframe

    def show_ranking(self):
        """ Returns: Ranking der IP Adressen für fehlgeschlagene Login Attempts der Form : IP | Anzahl """
        df = self.dataframe
        df_rank = df[df["status"] == "FAILED"].groupby("ip").size()
        return df_rank

    def show_linechart(self):
        """ Returns: formatiertes Dataframe für die Darstellung als LineChart """
        df = self.dataframe
        df_failed = df[df["status"] == "FAILED"].set_index("timestamp").resample("1h").size()
        return df_failed
