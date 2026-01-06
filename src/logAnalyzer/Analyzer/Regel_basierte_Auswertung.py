import pandas as pd

class RuleBased:
    # einstellungen in streamlit wären hierfür recht gut + eine für datetime window (class feature_extraction)
    def __init__(
        self,
        threshold_failed: int = 5,
        threshold_users: int = 3, 
        threshold_rate: float = 6.0 # in sek
    ):
        self.threshold_failed = threshold_failed
        self.threshold_users = threshold_users
        self.threshold_rate = threshold_rate

    def _evaluate_rules(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        df['rule_Total_failed_attempts'] = (df['Total_failed_attempts'] >= self.threshold_failed)

        df['rule_many_different_user_names'] = (df['unique_users'] >= self.threshold_users)

        df['rule_high_rate'] = df.apply(
            lambda row: (
                row['avg_time_between_attempts'] < self.threshold_rate
                and row['Total_failed_attempts'] >= self.threshold_failed
            ),
            axis=1
            )

        df['rule triggered'] = df[['rule_Total_failed_attempts', 'rule_many_different_user_names','rule_high_rate']].any(axis=1)
        print(df['avg_time_between_attempts'])
        return df

    
    def _calculate_threat_score(self, df: pd.DataFrame) -> pd.Series:
        # man könnte hier noch eine gewichtung hinzufügen , deshalb min funktion hier (kann derzeit aber entfernt werden und macht nichts ( sum ist ja 50))
        # regeln sind derzeit relativ gleich bewertet (fehlgeschlagene attempts etwas höher) -> algemein schlechtere unterscheidung z.B zwischen vielen fehlschlägen evtl hier unterscheiden zwischen high/mid/low risk aber nicht unbedingt notwendig
        # vorteil jedoch einfachere nachvolziehbarkeit/beurteilung des scores , und an sich ausreichend für einfache brute force angriffe (komplexere sollten durch den ml teil abgedeckt werden) (0-15 = low risk , 20-50 high risk)
        # 
        return df.apply(
            lambda row: min(
                 50,
                (20 if row['rule_Total_failed_attempts'] else 0) +
                (15 if row['rule_many_different_user_names'] else 0) +
                (15 if row['rule_high_rate'] else 0)
            ),
            axis=1
        )

    def detect(self, df: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
        data = self._evaluate_rules(features)
        data['threat_score'] = self._calculate_threat_score(data)

        result = df.merge(
            data[['ip', 'Total_failed_attempts','unique_users','rule_Total_failed_attempts',
                'rule_many_different_user_names','rule_high_rate','rule triggered','threat_score']],
            on='ip',
            how='left'
        )

        result[['rule_Total_failed_attempts','rule_many_different_user_names','rule_high_rate','rule triggered']] = (
        result[['rule_Total_failed_attempts', 'rule_many_different_user_names','rule_high_rate', 'rule triggered']].fillna(False)
    )
        result[['Total_failed_attempts','unique_users','threat_score']] = (
        result[['Total_failed_attempts','unique_users','threat_score']].fillna(0)
    )

        return result