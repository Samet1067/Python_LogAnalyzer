import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


class MLBased:
    """
    ML zur Erkennung anomaler IP-Adressen basierend auf extrahierten Features.

    Verwendet Isolation Forest auf standardisierten Features:
    - 'Total_failed_attempts'
    - 'unique_users'
    - 'time_span'
    - 'avg_time_between_attempts'

    Args:
    contamination : float, optional (default='auto')
    Anteil erwarteter Anomalien für IsolationForest .z.B (0,1 =10%)
    **kwargs : zusätzliche Argumente für IsolationForest. siehe :
    (https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html)
    sources:
    https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html
    https://ceur-ws.org/Vol-3842/paper3.pdf

    """
    def __init__(self, contamination: float = 'auto', **kwargs):  # **kwargs
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            **kwargs
        )

        self.scaler = StandardScaler()
        self.feature_cols = ['Total_failed_attempts', 'unique_users',
                             'time_span', 'avg_time_between_attempts']

    def fit(self, features: pd.DataFrame):
        """
        Trainiert das IsolationForest-Modell auf den gegebenen Features.

        Args:
        features : pd.DataFrame
        DataFrame mit den zu nutzenden Features pro IP-Adresse.

        Raises:
        ValueError
            Wenn len(feature) < 2.
        """
        if len(features) < 2:
            raise ValueError("at least 2 diff. ip needet to train")
        df = features[self.feature_cols]
        df_scaled = self.scaler.fit_transform(df)
        self.model.fit(df_scaled)

    def predict(self, dx: pd.DataFrame,
                features: pd.DataFrame) -> pd.DataFrame:
        """
        Klassifiziert IP-Adressen als Anomalie oder normal und
        berechnet invertierte normalisierte Scores.

        Args:
        dx : pd.DataFrame
            Original-Logdaten mit der Spalte 'ip'.
        features : pd.DataFrame
            Feature-DataFrame für die IP-Adressen.

        Returns:
        pd.DataFrame
            Originaldaten mit zusätzlichen Spalten:
            - 'iF_anomaly' (bool): True, wenn Anomalie erkannt
            - 'iF_score' (int): normalisierter Anomalie-Score (0-50)
        """
        df = features[self.feature_cols]
        df_scaled = self.scaler.transform(df)

        pred_df = self.model.predict(df_scaled)
        scores = self.model.decision_function(df_scaled)
        scores = -scores
        normalized_scores = self._normalize_scores(scores)

        ml_result = features[['ip']].copy()
        ml_result['iF_anomaly'] = (pred_df == -1)
        ml_result['iF_score'] = normalized_scores

        ml_result['iF_score'] = ml_result.apply(
            lambda row: row['iF_score'] if row['iF_anomaly'] else 0,
            axis=1)

        ml_result['iF_score'] = ml_result['iF_score'].astype(int)
        result = dx.merge(
                    ml_result,
                    on='ip',
                    how='left'
        )
        result['iF_anomaly'] = result['iF_anomaly'].fillna(False).astype(bool)
        result['iF_score'] = result['iF_score'].fillna(0).astype(int)

        return result

    def _normalize_scores(self, scores: np.ndarray) -> np.ndarray:
        """
        Skaliert die Anomalie-Scores auf einen Wertebereich
        von 0 bis 50.(Min/Max)

        Args:
        scores : np.ndarray
            Rohwerte aus IsolationForest.decision_function.

        Returns:
        np.ndarray
            Normalisierte Scores (0-50)
        """
        if scores.min() != scores.max():
            return (scores - scores.min()) / (scores.max() - scores.min()) * 50
        else:
            return scores * 0
