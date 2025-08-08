from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        df = df[df['open'] != 0]

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window=1):

        df['high'] = df['adj_high'].unstack()\
                                   .rolling(window=window)\
                                   .max()\
                                   .stack()
        df['low'] = df['adj_low'].unstack()\
                                 .rolling(window=window)\
                                 .min()\
                                 .stack()
        df['turover_window'] = df['turover']\
                                .unstack()\
                                .rolling(window=window)\
                                .mean()\
                                .stack()
        df['alpha'] = (df['adj_high'] - df['adj_low']) / df['turover_window']

        return df[['alpha']]