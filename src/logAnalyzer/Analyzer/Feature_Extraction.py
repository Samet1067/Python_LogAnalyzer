import pandas as pd

class FeatureExtraction:
    """
    Klasse zur Extraktion von Feature-Statistiken aus Log-Daten.
    
    Ermöglicht das Berechnen von features pro IP-Adresse,für regelbasierte /ml auswertung.
    
    """
    def __init__(self):
        pass

    def extractFeatures(self, df: pd.DataFrame) -> pd.DataFrame:
        failed_df = df[df['status'] == 'FAILED'].copy()

        ip_df = failed_df.groupby('ip').agg({
            'timestamp': ['count', 'min', 'max'],
            'user': lambda x: len({user for user in x})
        })

        ip_df.columns = ['Total_failed_attempts','first_attempt','last_attempt','unique_users']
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