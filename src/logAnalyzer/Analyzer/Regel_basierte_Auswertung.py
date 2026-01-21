import pandas as pd


class RuleBased:
    """
    Implementiert ein regelbasiertes System zur
    Erkennung verdächtiger IP Adressen
    auf Basis von aggregierten Login-Fehlerdaten (Features).

    Args:
    threshold_failed : int, optional (default = 5)
        Mindestanzahl fehlgeschlagener Loginversuche,
        um die Regel 'Total_failed_attempts' auszulösen.

    threshold_users : int, optional (default = 3)
        Mindestanzahl unterschiedlicher Benutzer,
        um die Regel 'many_different_user_names' auszulösen.

    threshold_rate : float, optional (default = 6.0)
        Maximale durchschnittliche Zeit zwischen Fehlversuchen,
        um die Regel 'high_rate' auszulösen.
    """
    def __init__(
        self,
        threshold_failed: int = 5,
        threshold_users: int = 3,
        threshold_rate: float = 6.0  # in sek.
    ):
        self.threshold_failed = threshold_failed
        self.threshold_users = threshold_users
        self.threshold_rate = threshold_rate

    def _evaluate_rules(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Wendet die definierten Regeln auf die Features pro IP-Adresse an.

        Args:
        df : pd.DataFrame
            DataFrame mit Features pro IP-Adresse,
            erzeugt durch FeatureExtraction.
            Erwartete Spalten:
            - 'Total_failed_attempts'
            - 'unique_users'
            - 'avg_time_between_attempts'

        Returns:
        pd.DataFrame
            DataFrame mit zusätzlichen booleschen Spalten für jede Regel:
            - 'rule_Total_failed_attempts'
            - 'rule_many_different_user_names'
            - 'rule_high_rate'
            - 'rule_triggered'(True wenn mindestens eine Regel ausgelöst wurde)
        """
        df = df.copy()

        df['rule_Total_failed_attempts'] = (
            df['Total_failed_attempts'] >= self.threshold_failed)

        df['rule_many_different_user_names'] = (
            df['unique_users'] >= self.threshold_users)

        df['rule_high_rate'] = df.apply(
            lambda row: (
                row['avg_time_between_attempts'] < self.threshold_rate
                and row['Total_failed_attempts'] >= self.threshold_failed
            ),
            axis=1
            )
        rule_columns = [col for col in df.columns if col.startswith("rule_")]
        df['rule_triggered'] = df[rule_columns].any(axis=1)

        return df

    def _calculate_threat_score(self, df: pd.DataFrame) -> pd.Series:
        """
        Berechnet einen Bedrohungsverdachtswert
        (Threat Score) basierend auf den Regeln.
        min function für evtl. zuküntige gewichtung

        Die Regeln haben die folgenden Punkte:
        - 'Total_failed_attempts': 20 Punkte
        - 'many_different_user_names': 15 Punkte
        - 'high_rate': 15 Punkte
        Maximum liegt bei 50 Punkten.

        Args:
            df : pd.DataFrame
            DataFrame mit booleschen Regelspalten,
            wie von _evaluate_rules erzeugt.

        Returns:
        pd.Series
            Serie mit ganzzahligen Threat Scores für jede IP-Adresse.
        """
        return df.apply(
            lambda row: min(
                 50, (
                    20 if row['rule_Total_failed_attempts'] else 0) + (
                    15 if row['rule_many_different_user_names'] else 0) + (
                    15 if row['rule_high_rate'] else 0)
            ),
            axis=1
        )

    def detect(self, df: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
        """
        Führt die Regelbewertung und Threat-Score-Berechnung durch
        und kombiniert diese mit den Original-Logs.

        Args:
        df : pd.DataFrame
            Original-Logdaten mit der Spalte 'ip'.

        features : pd.DataFrame
            Features pro IP-Adresse, typischerweise
            erzeugt durch FeatureExtraction.

        Returns:
        pd.DataFrame
            DataFrame mit allen ursprünglichen Logdaten plus
            den folgenden zusätzlichen Spalten:
            - 'Total_failed_attempts', 'unique_users'
            - 'rule_Total_failed_attempts', 'rule_many_different_user_names',
              'rule_high_rate', 'rule_triggered'
            - 'threat_score'
        """
        data = self._evaluate_rules(features)
        data['threat_score'] = self._calculate_threat_score(data)

        result = df.merge(
            data[['ip', 'Total_failed_attempts', 'unique_users',
                  'rule_Total_failed_attempts',
                  'rule_many_different_user_names', 'rule_high_rate',
                  'rule_triggered', 'threat_score']],
            on='ip',
            how='left'
        )

        result[['rule_Total_failed_attempts', 'rule_many_different_user_names',
                'rule_high_rate', 'rule_triggered']] = (result[[
                 'rule_Total_failed_attempts',
                 'rule_many_different_user_names',
                 'rule_high_rate', 'rule_triggered']]
                 .fillna(False).astype(bool)
        )
        result[['Total_failed_attempts', 'unique_users', 'threat_score']] = (
            result[['Total_failed_attempts', 'unique_users', 'threat_score']]
            .fillna(0).astype(int)
        )

        return result
