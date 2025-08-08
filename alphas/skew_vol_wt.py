from .alpha_helpers import *
import pandas as pd

# v1
# def skew_calc(date, univ):
#     df = loader_1min_single('1min', date, univ)
#
#     df = df.set_index(['date', 'time', 'code'])
#
#     weight = df['volume'].unstack() / df['volume'].unstack().sum()
#
#     # v1
#     price_wt_mean = (weight * df['close'].unstack()).sum().astype(int)
#
#     skewness = (((df['close'].unstack() - price_wt_mean) / df['close'].unstack().std()) ** 3 \
#                * weight).sum()
#
#     #v2
#     # price_wt_mean = (weight * df['close'].unstack()).sum().astype(int)
#     #
#     # skewness = - (((df['close'].unstack() - price_wt_mean) / df['close'].unstack().std()) ** 3 \
#     #            * weight).sum()
#
#     # v2
#     # price_wt_mean = (weight * df['close'].unstack()).sum().astype(int)
#     # skewness = ((df['close'].unstack() * weight - price_wt_mean).sum() / df['close'].unstack().std()) ** 3
#
#     # v3
#     # price_mean = df['close'].unstack().mean().astype(int)
#     # skewness = ((df['close'].unstack() * weight - price_mean).sum() / df['close'].unstack().std()) ** 3
#
#
#     new_df = pd.DataFrame({'alpha': skewness.to_numpy()}, index = df.reset_index('time').index.unique())
#
#     print(f'Saving alpha {date}')
#     output_path = os.path.join(alpha_save_path, 'skew_vol_wt', 'zz9999_v1')
#     output_file = os.path.join(output_path, 'zz9999', date.strftime('%Y%m%d') + '.pkl')
#
#     directory = os.path.dirname(output_file)
#     if not os.path.exists(directory):
#         os.makedirs(directory)
#
#     save_pkl_file(output_file, new_df)
#
#     return new_df

class alpha:
    def __init__(self, date, config):
        self.alpha_score_df = self.get_alpha(date, config)

    def get_alpha(self, date, config):
        # print(f'Calculating alpha for {date}')
        univ = config['univ']
        df = loader_1min_single('1min', date, univ)

        df = df.set_index(['date', 'time', 'code'])

        weight = df['volume'].unstack() / df['volume'].unstack().sum()

        # v1
        price_wt_mean = (weight * df['close'].unstack()).sum().astype(int)

        skewness = (((df['close'].unstack() - price_wt_mean) / df['close'].unstack().std()) ** 3 \
                   * weight).sum()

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
        #
        # return df
