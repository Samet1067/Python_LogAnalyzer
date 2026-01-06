import pandas as pd

class FeatureExtraction:
    
    def __init__(self, time_window_days: int = None):
        self.time_window_days = time_window_days

    #time window funktioniert noch nicht richtig wen die datei über ein jahr hinaus geht , formatierung in parser wäre gut
    # benötigt wird das hinzufügen von  jahren und  funktionalität  zur erhöhung des jahres wenn der 31.12 überschritten wird . 
    #(spezifisches jahr dabei egal da nicht gg. standartmäßig beginnt es bei 1900 wen nichts angegeben wird )
    def extractFeatures(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.time_window_days is not None:
            cutoff = df['timestamp'].max() - pd.Timedelta(days = self.time_window_days)
            df = df[df['timestamp'] >= cutoff].copy()

        failed_df = df[df['status'] == 'FAILED'].copy()

        ip_df = failed_df.groupby('ip').agg({
            'timestamp': ['count', 'min', 'max'],
            'user': lambda x: len(set(x))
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