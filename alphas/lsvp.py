from .alpha_helpers import *

class alpha:
    def __init__(self, date, config):
        univ = config['univ']

        self.alpha_score_df = self.get_alpha(date, univ)

    def get_alpha(self, date, univ):
        df = loader_1min_single('1min', date, univ)
        df = df[df['volume'] != 0]

        df = df.set_index(['date', 'time', 'code'])
        # fill 0 rows
        try:
            fill_0_index = (df.drop(columns=['pre_close'])==0).all(axis=1)
            df.loc[fill_0_index, ['open', 'high', 'low', 'close']] = df.loc[fill_0_index, 'pre_close']
        except:
            pass

        ret = df['close'].unstack().pct_change()
        mean_ret_std_t = ret.std(axis=1).mean()
        ls_t = ret.std(axis=1) > mean_ret_std_t

        # 市场未分化
        vol_lst = df['volume'].unstack()[ls_t].stack().rename('volume').to_frame()
        mkt_vol = df['volume'].unstack().sum(axis=1)[ls_t].rename('mkt_vol').to_frame()

        merged_vol = (vol_lst.reset_index()\
                              .merge(mkt_vol, on = ['date', 'time'], how = 'left'))\
                              .set_index(['date', 'time', 'code'])

        lsvp = merged_vol.groupby('code')\
                         .apply(lambda x: x.corr().iloc[0,1])\
                         .abs()\
                         .rename('alpha')\
                         .to_frame()
        lsvp['date'] = date
        lsvp = lsvp.reset_index().set_index(['date', 'code'])

        return lsvp

        # 市场分化
        # alpha = ret[~ls_t].mean().rename('alpha').to_frame()
        # alpha['date'] = date
        # alpha = alpha.reset_index().set_index(['date', 'code'])

        # return alpha

