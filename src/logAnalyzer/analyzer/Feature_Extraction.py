import pandas as pd
from datetime import datetime


class FeatureExtraction:
    """
    Klasse zur Extraktion von Feature-Statistiken aus Log-Daten.
    Ermöglicht das Berechnen von features pro IP-Adresse,
    für regelbasierte /ml auswertung.


    sources : https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby
              https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.apply.html#pandas.DataFrame.apply
    """

    def __init__(self):
        pass

    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Berechnet Features auf basis von gegebenen Merkmalen
        (ip,user,zeit,Status)
        Args:   df: pd.Dataframe mit Original Daten
        Returns: pd.Dataframe
                - ip: Ip Adresse
                - Total_failed_attempts: maximale anzahl an fehlversuchen
                - first_attempt , last_attempt : erster und letzter
                  fehlerhafter loginversuch
                - unique_users: anzahl der einzigartigen nutzernahmen
                  auf die zugegriffen wird von der selben ip
                - time_span: zeitspanne zweichen dem ersten und
                  letzten fehlversuch
                - avg_time_between_attempts: durchschnittliche zeit
                  aufeinander folgender fehlversuche
        """
        failed_df = df[df['status'] == 'FAILED'].copy()

        ip_df = failed_df.groupby('ip').agg({
            'timestamp': ['count', 'min', 'max'],
            'user': lambda x: len(set([user for user in x]))
            # list comprehension, besser wäre direkt
            # 'user': lambda x: len({user for user in x})
        })

        ip_df.columns = ['Total_failed_attempts', 'first_attempt',
                         'last_attempt', 'unique_users']
        ip_df = ip_df.reset_index()

        ip_df['time_span'] = (
                ip_df['last_attempt'] - ip_df['first_attempt']
        ).dt.total_seconds()

        ip_df['avg_time_between_attempts'] = ip_df.apply(
            lambda row: (
                row['time_span'] / (row['Total_failed_attempts'] - 1)
                if row['Total_failed_attempts'] > 1 else 0
            ),
            axis=1
        )

        return ip_df

    def cut(self, df: pd.DataFrame, start: datetime, end: datetime) -> pd.DataFrame:
        """
        Filtert die Logdaten auf einen angegebenen Zeitbereich.

        Es werden ausschließlich Einträge berücksichtigt, deren Zeitstempel
        zwischen dem Start- und Endzeitpunkt liegen.

        Args:
            df : pd.DataFrame
               DataFrame mit Login-Ereignissen und einer `timestamp`-Spalte.
            start : datetime
                    Startzeitpunkt des gewünschten Zeitraums.
            end : datetime
                  Endzeitpunkt des gewünschten Zeitraums.
        Returns:
               pd.DataFrame
               Gefiltertes DataFrame mit Ereignissen innerhalb des Zeitraums.
    """

        return df[(df['timestamp'] >= start) & (df['timestamp'] <= end)].copy()
