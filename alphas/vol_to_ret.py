from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window_vol = config['params']['window_vol']
        window_ret = config['params']['window_ret']

        self.alpha_score_df = self.get_alpha(df, window_vol, window_ret)

    def get_alpha(self, df, window_vol, window_ret):
        df['return'] = df[['adj_close']].unstack()\
                                        .pct_change()\
                                        .stack()

        df['std_ret'] = df['return'].unstack()\
                                     .rolling(window=window_ret)\
                                     .std()\
                                     .stack()

        df['volume_window'] = df['adj_volume'].unstack()\
                                              .rolling(window_vol)\
                                              .sum()\
                                              .stack()
        # v1
        # df['alpha'] = df['volume_window'] / df['return']

        # v2
        # df['alpha'] = (df['volume_window'] / df['return']).abs()

        # v3
        df['alpha'] = - df['volume_window'] / df['std_ret']

        return df[['alpha']]