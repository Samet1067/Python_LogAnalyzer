import pandas as pd

class evaluate:
  
    def __init__(self, rule_weight: float = 1.0, ml_weight: float = 1.0):
        
        self.rule_weight = rule_weight
        self.ml_weight = ml_weight
        
 
    def combine_scores(self, df: pd.DataFrame) -> pd.DataFrame:    
        df['hybrid_score'] = (
            df['threat_score'] * self.rule_weight + 
            df['iF_score'] * self.ml_weight ).astype(int)
        
        return df
   
    #todo evtl anpassbare gewichtung wenn noch zeit übrig ist
    
    #todo etwas analyse dazu evtl fp/fn mit synth files. 
