from .alpha_helpers import *
from backtester.utils.alpha_operators import *

class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window_vol = config['params']['window_vol']
        window_ret = config['params']['window_ret']

        self.alpha_score_df = self.get_alpha(df, window_vol, window_ret)

    def get_alpha(self, df, window_vol = 5, window_ret = 1):
        grouped_df = df[['adj_close']].reset_index('code').groupby('code', as_index=False)

        # v1
        # return_df = stddev(grouped_df, window=window)[['adj_close']]
        # return_df = return_df.reorder_levels(['date', 'code']).sort_index().rename(columns={'adj_close': 'alpha'})

        # v2
        # std = stddev(grouped_df, window=window_vol)[['adj_close']]
        # std = std.reorder_levels(['date', 'code']).sort_index().rename(columns={'adj_close': 'std'})
        #
        # ret = df[['adj_close']].groupby('code').pct_change(periods = window_ret).rename(columns={'adj_close': 'ret'})
        # ret['alpha'] = rank(ret['ret']) * rank(-std['std'])

        # # v3
        # std = stddev(grouped_df, window=window_vol)[['adj_close']]
        # std = std.reorder_levels(['date', 'code']).sort_index().rename(columns={'adj_close': 'std'})
        #
        # ret = df[['adj_close']].groupby('code').pct_change(periods = window_ret).rename(columns={'adj_close': 'ret'})
        #
        # ret['alpha'] = rank(ret['ret'] / std['std'])
        #
        # v4
        std = stddev(grouped_df, window=window_vol)[['adj_close']]
        std = std.reorder_levels(['date', 'code']).sort_index().rename(columns={'adj_close': 'std'})

        ret = df[['adj_close']].groupby('code').pct_change(periods = window_ret).rename(columns={'adj_close': 'ret'})

        ret['alpha'] = - rank(ret['ret'] / std['std']) * rank(df['adj_volume'])

        return ret[['alpha']]