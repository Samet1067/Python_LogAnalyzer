import pandas as pd

class evaluate:
    """
    Berechnet hybride Scores aus regelbasierten und iForrest bewertungen.
    Skalierung zur mergewichtung der einzelnen scores erfolgt gegensätzlich und sollte nicht größer/kleiner als 2 gesetzt werden
    um einen score in range 0-100 zu erhalten
    
    Args:
        rule_weight : float, optional (default = 1.0)
            Gewicht des regelbasierten Scores. Werte <1 erhöhen das Gewicht des iF_score.
        max_weight : float, optional (default = 2.0)
            Maximale Summe der beiden Gewichtungen.

        Raises:
        ValueError
            Wenn rule_weight nicht zwischen 0 und max_weight liegt.
        
    """  
    def __init__(self, rule_weight: float = 1.0, max_weight: float = 2.0):

        self.rule_weight = rule_weight
        self.max_weight = max_weight
        
        if not 0 <= rule_weight <= max_weight:
           raise ValueError("rule_weight muss zwischen 0 und max_weight liegen")
 
    def combine_scores(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Berechnet den hybriden Endscore zur Risiko-Bewertung.

        Args:
        df : pd.DataFrame
            DataFrame mit den Spalten:
            - 'threat_score' : Regelbasierter Score
            - 'iF_score' : ML-basierter Score

        Returns:
        pd.DataFrame
            DataFrame mit einer zusätzlichen Spalte:
            - 'hybrid_score' : kombinierter Score 
        """
        iF_weight = self.max_weight - self.rule_weight
        df['hybrid_score'] = (
            df['threat_score'] * self.rule_weight +
            df['iF_score'] * iF_weight
        ).astype(int)
        
        return df
   
    

    #todo etwas analyse dazu evtl fp/fn mit synth files. 
