from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window=1):
        df['buy_vol_agg'] = df['buy_vol'].unstack()\
                                         .rolling(window)\
                                         .sum()\
                                         .stack()

        df['sell_vol_agg'] = df['sell_vol'].unstack()\
                                         .rolling(window)\
                                         .sum()\
                                         .stack()

        df['alpha'] = (df['buy_vol_agg'] - df['sell_vol_agg']) / (df['buy_vol_agg'] + df['sell_vol_agg'])

        return df[['alpha']]