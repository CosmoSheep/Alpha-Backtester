from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window_std = config['params']['window_std']
        window_mean = config['params']['window_mean']

        self.alpha_score_df = self.get_alpha(df, window_std, window_mean)

    def get_alpha(self, df, window_std, window_mean):

        df['return'] = df['adj_close'].unstack()\
                                      .pct_change()\
                                      .stack()

        # df['turover'] = df['turover'].unstack()\
        #                              .rolling(window=window)\
        #                              .sum()\
        #                              .stack()

        df['iliq'] = df['return'].abs() / df['turover']
        df['iliq_std'] = df['iliq'].unstack()\
                                   .rolling(window=window_std)\
                                   .std()\
                                   .stack()
        df['iliq_mean'] = df['iliq'].unstack()\
                                    .rolling(window=window_mean)\
                                    .mean()\
                                    .stack()

        df['alpha'] = df['iliq_std'] / df['iliq_mean']

        return df[['alpha']]