from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window):

        df['return_window'] = df['adj_close'].unstack()\
                                      .pct_change(periods=window)\
                                      .stack()

        df['turover_window'] = df['turover'].unstack()\
                                            .rolling(window=window)\
                                            .sum()\
                                            .stack()

        df['alpha'] = df['return_window'].abs() / df['turover_window']

        return df[['alpha']]