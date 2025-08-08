from .alpha_helpers import *
import pandas as pd

class alpha:
    def __init__(self, date, config):
        univ = config['univ']
        vol_shift = config['params']['vol_shift']
        agg_window = config['params']['agg_window']

        self.alpha_score_df = self.get_alpha(date, univ, vol_shift, agg_window)

    def get_alpha(self, date, univ, vol_shift, agg_window):
        df = loader_1min_single('1min', date, univ)
        df = df[df['volume'] != 0]

        # fill 0 rows
        try:
            df = df.set_index(['date', 'time', 'code'])
            fill_0_index = (df.drop(columns=['pre_close'])==0).all(axis=1)
            df.loc[fill_0_index, ['open', 'high', 'low', 'close']] = df.loc[fill_0_index, 'pre_close']
        except:
            pass


        if agg_window > 1:
            df = df.reset_index().set_index(['date', 'time'])
            df['datetime'] = [pd.Timestamp.combine(date, time) for date, time in df.index]

            df = df.set_index('datetime').groupby('code').resample(str(agg_window) + 'T').agg(
                {
                    'pre_close': 'first',
                    'open': 'first',
                    'high': 'max',
                    'low': 'min',
                    'close': 'last',
                    'volume': 'sum',
                })

            df['time'] = df.reset_index().set_index('datetime').index.time
            df['date'] = df.reset_index().set_index('datetime').index.date

        df = df.reset_index().set_index(['date', 'time', 'code'])
        abs_ret = df['close'].unstack().pct_change().abs().stack().rename('abs_return').to_frame()
        vol_shift = df[['volume']].groupby('code').shift(vol_shift)

        alpha = abs_ret.merge(vol_shift, on = ['date', 'time', 'code'])\
                              .dropna(how='any')\
                              .groupby('code')\
                              .apply(lambda x: x.corr().iloc[0,1])\
                              .rename('alpha')\
                              .to_frame()

        alpha['date'] = date
        alpha = alpha.reset_index().set_index(['date', 'code']).sort_index()

        return alpha


