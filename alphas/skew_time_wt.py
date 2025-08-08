from .alpha_helpers import *
import pandas as pd

class alpha:
    def __init__(self, date, config):
        self.alpha_score_df = self.get_alpha(date, config)

    def get_alpha(self, date, config):
        univ = config['univ']
        df = loader_1min_single('1min', date, univ)
        df = df.set_index(['date', 'time'])

        weight_arr = [(i-1)**2 +1 for i in np.linspace(0, 2, 240, endpoint=True)]
        weight = pd.DataFrame({'weight': weight_arr}, index=df.index.unique())
        weight /= weight.sum()

        df = df.merge(weight, on = ['date', 'time'], how = 'inner')\
               .set_index('code', append = True)
        weight = df['weight'].unstack()

        price_wt_mean = (weight * df['close'].unstack()).sum().astype(int)

        # v1
        skewness =  (((df['close'].unstack() - price_wt_mean) / df['close'].unstack().std()) ** 3 \
                   * weight).sum()
        #
        #
        # new_df = pd.DataFrame({'alpha': skewness.to_numpy()}, index = df.reset_index('time').index.unique())

        # v2
        new_df = -pd.DataFrame({'alpha': skewness.to_numpy()}, index = df.reset_index('time').index.unique())

        return new_df
        # univ_name = config['univ']
        # start_date = config['start_date']
        # end_date = config['end_date']
        #
        # date_list = get_available_dates(start_date, end_date)
        #
        # tasks = ((date, univ_name) for date in date_list)
        #
        # with Pool() as pool:
        #     df = pool.starmap_async(skew_calc, tasks)
        #     df.wait()
        #
        # df = df.get()
        # df = pd.concat(df).sort_index()


