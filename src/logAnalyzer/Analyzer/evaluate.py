import pandas as pd

class Evaluate:
    """
    Berechnet hybride Scores aus regelbasierten und iForrest bewertungen.
    Skalierung zur mergewichtung der einzelnen scores erfolgt gegensätzlich und sollte nicht größer/kleiner als 2 gesetzt werden
    um einen score in range 0-100 zu erhalten
    
    """  
    def __init__(self, rule_weight: float = 1.0, max_weight: float = 2.0):
        """
        Args:
            rule_weight (float): Gewicht des regelbasierten scores werte < 1 -> größerer gewichtung des iF_scores und umgekehrt
            max_weight (float): Maximalwert, den die beiden scores zusammen ergeben (2)
        """
        self.rule_weight = rule_weight
        self.max_weight = max_weight
        
        if not 0 <= rule_weight <= max_weight:
           raise ValueError("rule_weight muss zwischen 0 und max_weight liegen")
 
    def combine_scores(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Berechnet den hybriden Endscore zur risiko bewertung.
        score scaliert gegenseitig 
        """
        iF_weight = self.max_weight - self.rule_weight
        df['hybrid_score'] = (
            df['threat_score'] * self.rule_weight +
            df['iF_score'] * iF_weight
        ).astype(int) #evtl round() vorher 
        
        return df
   
    #todo evtl anpassbare gewichtung wenn noch zeit übrig ist
    
    #todo etwas analyse dazu evtl fp/fn mit synth files. 
