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

        # ret = df['close'].unstack().pct_change()
        ret = df['close'] / df['pre_close'] - 1
        mean_ret_t = ret.mean(axis=1)
        std_ret_t = ret.std(axis=1)

        e_t = ret.sub(mean_ret_t, axis=0).abs()
        e_t_mean = e_t.mean(axis=1)
        e_t_std = e_t.std(axis=1)

        # z_score
        z_scores = e_t.sub(e_t_mean, axis=0).div(e_t_std, axis = 0)
        alpha = z_scores.mean().rename('alpha').to_frame()

        alpha['date'] = date
        alpha = alpha.reset_index().set_index(['date', 'code'])

        # z_score - volume correlation
        # z_scores = e_t.sub(e_t_mean, axis=0)\
        #               .div(e_t_std, axis = 0)\
        #               .stack()\
        #               .rename('z_score')\
        #               .to_frame()
        #
        # alpha = z_scores.merge(df[['volume']], on = ['date', 'time', 'code'], how = 'inner')\
        #                 .groupby('code')\
        #                 .apply(lambda x: x.corr().iloc[0,1])\
        #                 .rename('alpha')\
        #                 .to_frame()

        # z_score - vol_ratio correlation
        # z_scores = e_t.sub(e_t_mean, axis=0)\
        #               .div(e_t_std, axis = 0)\
        #               .stack()\
        #               .rename('z_score')\
        #               .to_frame()
        #
        # vol_ratio = df['volume'].unstack()\
        #                         .div(df['volume'].unstack().sum(axis=1), axis=0)\
        #                         .stack()\
        #                         .rename('vol_ratio')\
        #                         .to_frame()
        #
        # alpha = z_scores.merge(vol_ratio, on = ['date', 'time', 'code'], how = 'inner')\
        #                 .groupby('code')\
        #                 .apply(lambda x: x.corr().iloc[0,1])\
        #                 .rename('alpha')\
        #                 .to_frame()

        # alpha['date'] = date
        # alpha = alpha.reset_index().set_index(['date', 'code'])

        return alpha
        # es_t = e_t > e_t.median(axis=1)
        # ret_est = df['return'].unstack()[es_t].abs().stack().rename('return').to_frame()
        # e_est = e_t[es_t].stack().rename('e_ret').to_frame()
        # vol_est = df['volume'].unstack()[es_t].stack().rename('volume').to_frame()
        # mkt_vol = df['volume'].unstack().sum(axis=1).rename('mkt_vol').to_frame()


        # merged_df = e_est.reset_index()\
        # merged_df = ret_est.reset_index()\
        # merged_df = vol_est.reset_index()\
        #                    .merge(mkt_vol, on = ['date', 'time'], how = 'left')\
        #                    .set_index(['date', 'time','code'])
        #
        # alpha = merged_df.groupby('code')\
        #                  .apply(lambda x: x.corr().iloc[0,1])\
        #                  .rename('alpha')\
        #                  .to_frame()
        #
        # alpha['date'] = date
        # alpha = alpha.reset_index().set_index(['date', 'code'])
        #
        # return alpha