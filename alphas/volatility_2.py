from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window_short = config['params']['window_short']
        window_long = config['params']['window_long']

        self.alpha_score_df = self.get_alpha(df, window_short, window_long)

    def get_alpha(self, df, window_short = 5, window_long = 60):
        df['return'] = df['adj_close'].unstack().pct_change().stack()
        df[f"{window_short}d_vol"] = df['return'].unstack().rolling(window_short).std().stack()
        df[f"{window_long}d_vol"] = df['return'].unstack().rolling(window_long).std().stack()
        df['alpha'] = (df[f"{window_short}d_vol"] / df[f"{window_long}d_vol"]) - 1

        return -df[['alpha']]