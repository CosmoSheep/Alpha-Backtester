from .alpha_helpers import *
import pandas as pd

class alpha:
    def __init__(self, date, config):
        self.alpha_score_df = self.get_alpha(date, config)

    def get_alpha(self, date, config):
        univ = config['univ']

        df = loader_1min_single('1min', date, univ)

        # fill 0 rows
        try:
            fill_0_index = (df.drop(columns=['pre_close'])==0).all(axis=1)
            df.loc[fill_0_index, ['open', 'high', 'low', 'close']] = df.loc[fill_0_index, 'pre_close']
        except:
            pass

        day_low = df['low'].unstack().min()
        day_high = df['high'].unstack().max()
        vol_weight = df['volume'].unstack() / df['volume'].unstack().sum()
        price_pos = (df['close'].unstack() - day_low) / (day_high - day_low)

        score = price_pos.corrwith(vol_weight)
        alpha = pd.DataFrame({'alpha': score.to_numpy()}, index = df.reset_index('time').index.unique())
        # alpha = alpha.apply(lambda x: (x - x.median()) / x.std())\
        #              .abs()\
        #              .rank(pct=True, ascending=False)

        return alpha