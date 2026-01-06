import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

class MLBased:
    #todo kwargs parameter in main setzen
    def __init__(self, contamination: float = 'auto', **kwargs):
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            **kwargs
        )

        self.scaler = StandardScaler()
        self.feature_cols = ['Total_failed_attempts','unique_users','time_span','avg_time_between_attempts']

    def fit(self, features: pd.DataFrame):
        df = features[self.feature_cols]
        df_scaled = self.scaler.fit_transform(df)
        self.model.fit(df_scaled)

    def predict(self, dx: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
        df = features[self.feature_cols]
        df_scaled = self.scaler.transform(df)

        pred_df= self.model.predict(df_scaled)
        scores = self.model.decision_function(df_scaled)
        scores = -scores 
        normalized_scores = self._normalize_scores(scores)

        ml_result = features[['ip']].copy()
        ml_result['iF_anomaly'] = (pred_df == -1)
        ml_result['iF_score'] = normalized_scores

        ml_result['iF_score'] = ml_result.apply(
        lambda row: row['iF_score'] if row['iF_anomaly'] else 0,
        axis=1 )

        ml_result['iF_score'] = ml_result['iF_score'].astype(int)

        result = dx.merge(
        ml_result,
        on='ip',
        how='left'
    )
        result['iF_anomaly'] = result['iF_anomaly'].fillna(False)
        result['iF_score'] = result['iF_score'].fillna(0)

        return result

    def _normalize_scores(self, scores: np.ndarray) -> np.ndarray:
        return (scores - scores.min()) / (scores.max() - scores.min()) * 50