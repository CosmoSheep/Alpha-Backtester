from .alpha_helpers import *
from backtester.utils.alpha_operators import *

class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window = 20):

        # v1
        return_df = df[['adj_close']].groupby('code').pct_change().dropna()
        return_df = return_df.rename(columns={'adj_close': 'return'})

        return_df['reletive_turnover'] = (return_df['return'] > 0) * df['turover'] \
                                       - (return_df['return'] < 0) * df['turover']

        turover_window = return_df[['reletive_turnover']].reset_index('code')\
                        .groupby('code').rolling(window=20).sum().dropna()

        turover_window = turover_window[['reletive_turnover']].reorder_levels(['date', 'code']).sort_index()

        turover_window['alpha'] = - rank(turover_window[['reletive_turnover']].groupby('date'))

        return turover_window[['alpha']]