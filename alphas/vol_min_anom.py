from .alpha_helpers import *
import numpy as np

START_DATE = '20180101'
END_DATE = '20201231'

def data_prep(date, config):
    lookback_window = config['params']['lookback_window']
    df = loader_1min_daily('1min', START_DATE, END_DATE, ['volume'], adjust = False)
    df = df.loc[:date]
    adj_df = loader_other_info('adj_fct', START_DATE, END_DATE)

    df = df.merge(adj_df, on = ['date', 'code'], how = 'left')\
           .set_index('code', append=True)\
           .sort_index()
    vol = df['volume'].unstack()
    adj = df['cum_adjf'].unstack()
    adj_vol = vol * adj / adj.iloc[-1]

    mean_vol_df = (adj_vol.shift()\
                          .rolling(lookback_window, min_periods = lookback_window)\
                          .mean() / 240)\
                          .loc[date]\
                          .rename('mean_min_vol')\
                          .to_frame()\
                          .dropna()

    return mean_vol_df
    # lookback_df = df.query(f'date != {date.strftime("%Y%m%d")}')
    # lookback_df = df['adj_volume'].unstack()\
    #                               .shift()\
    #                               .rolling(lookback_window, min_periods = lookback_window)\
    #                               .mean() / 240


    # return lookback_df.loc[date].rename('mean_min_vol').to_frame().dropna()


class alpha:
    def __init__(self, date, config):
        lookback_df = data_prep(date, config)

        univ = config['univ']
        df = loader_1min_single('1min', pd.Timestamp(date), univ)
        agg_func = config['params']['agg_func']

        self.alpha_score_df = self.get_alpha(lookback_df, df, agg_func)

    def get_alpha(self, lookback_df, df, agg_func):
        df = df.reset_index()\
               .merge(lookback_df, on = 'code', how = 'left')\
               .set_index(['date', 'code', 'time'])

        #raw_value, v1 alpha
        raw_score = (df['volume'] / df['mean_min_vol']).unstack()\
                                                    .apply(agg_func, axis=1)\
                                                    .rename('alpha')\
                                                    .to_frame()
        # v2 mean_zscore
        # alpha = - raw_score.apply(lambda x: (x - x.mean()) / x.std()).abs()

        # v3 median
        # alpha = - raw_score.apply(lambda x: (x - x.median()) / x.std()).abs()

        # v4 median_quantile
        # alpha = raw_score.apply(lambda x: (x - x.median()) / x.std())\
        #                  .abs()\
        #                  .rank(pct=True, ascending=False)

        # v5
        # alpha = (df['volume'] / df['mean_min_vol']-1).unstack()\
        #                                             .apply(agg_func, axis=1)\
        #                                             .rename('alpha')\
        #                                             .to_frame()

        # v6, log-transform ratio
        raw_score = np.log(raw_score)
        alpha = - raw_score.apply(lambda x: (x - x.mean()) / x.std()).abs()

        return alpha
