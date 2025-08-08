from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        price_df = data_prep(config, adjust=True)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(price_df, order_vol_df, window)

    def get_alpha(self, price_df, order_vol_df, window, percentile):
        order_vol_df['act_pos'] = (df['large_buy'] - df['large_sell']) / (df['large_buy'] + df['large_sell'])
        order_vol_df['act_neg'] = (df['small_buy'] - df['small_sell']) / (df['small_buy'] + df['small_sell'])

        price_df['return'] = price_df['adj_close'].unstack()\
                                                  .pct_change()\
                                                  .stack()

        ret = price_df['return'].unstack()
        low_mask = ret < ret.rolling(window).quantile(percentile)
        high_mask = ret >= ret.rolling(window).quantile(1-percentile)

        df = order_vol_df.merge(price_df, how='outer', on = ['date', 'code']).sort_index()



        return df[['alpha']]