from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window):
        # v1
        df['signal'] = (df['twap'] - df['low']) / (df['high'] - df['low'])
        new_df = df['signal'].unstack()\
                                  .rolling(window=window, min_periods=window)\
                                  .mean().stack().rename('alpha').to_frame()

        # v2
        # df['alpha'] = df['twap'] / df['open']
        return new_df