from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window_short = config['params']['window_short']
        window_long = config['params']['window_long']

        self.alpha_score_df = self.get_alpha(df, window_short, window_long)

    def get_alpha(self, df, window_short, window_long):


        df['tor_short'] = df['turover'].unstack()\
                                            .rolling(window=window_short)\
                                            .mean()\
                                            .stack()
        df['tor_long'] = df['turover'].unstack()\
                                            .rolling(window=window_long)\
                                            .mean()\
                                            .stack()
        df['alpha'] = df['tor_short'] / df['tor_long']

        return -df[['alpha']]