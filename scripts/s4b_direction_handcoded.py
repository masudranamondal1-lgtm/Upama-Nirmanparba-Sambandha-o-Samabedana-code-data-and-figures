"""Hand coding (by me, reading each sentence) of the direction of every 'X-র মতো' simile whose source word is river- or human-domain."""
import pandas as pd
H = {61:'river→human',282:'river→human',452:'river→human',496:'river→human',545:'river→human',547:'river→human',551:'river→human',593:'river→human',636:'river→human',
     674:'river→human',680:'river→human',683:'river→human',691:'river→human',696:'river→human',700:'river→human',945:'river→human',949:'river→human',
     489:'human→river',607:'human→river',634:'human→river',702:'human→river',761:'human→river',493:'reciprocal',
     941:'river→abstract (literature)',942:'river→abstract (literature)',1012:'river→abstract (morality)',1111:'river→abstract (movement)',1000:'river→river (all rivers like Ichhamati)'}
NOTE = {700:'Gautam marks this as a man\'s view of women', 493:'Gautam states the reciprocity as a thesis', 607:'BBC report on the Turag ruling', 489:'rights discourse', 634:'rights discourse, as a question to Debabrata',
        1000:'Medha: the pyramid of society-state-family makes every river like Ichhamati', 702:'river like a woman who lost both banks', 761:'Ichhamati waterless like an anaemic mother'}
S = pd.read_csv('../out/data/A3_simile_mato_instances.csv')
S = S[S.source_domain != 'other'].drop_duplicates('para', keep='first').copy()
S['direction_handcoded'] = [H.get(p, 'not cross-domain (human→human or idiom)') for p in S.para]
S['note'] = [NOTE.get(p, '') for p in S.para]
S[['para', 'section', 'source_word', 'direction_handcoded', 'note', 'sentence']].to_csv('../out/data/A5_simile_direction_handcoded.csv', index=False)
print(S.direction_handcoded.value_counts().to_string())
