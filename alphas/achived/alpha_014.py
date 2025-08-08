from multiprocessing import Pool
from loaders import *
from tools import *
from alpha_operators import *

import logging

class alpha:
    def __init__(self, univ_name, start_date, end_date):
        self.df = loader_1min_daily('1min', start_date, end_date, ['close', 'open', 'accvolume'], adjust = True)

        self.df = filter_univ(self.df, univ_name, start_date, end_date)

        self.df['return'] = self.df['adj_close'].groupby('code').pct_change()

        code_list = self.df.index.get_level_values('code').unique().to_list()
        tasks = ((self.df.query(f'code == {i}'),) for i in code_list)
        # print(len(code_list))

        with Pool() as pool:
            alpha_df = pool.starmap_async(self.get_alpha, tasks)
            alpha_df.wait()

        alpha_df = alpha_df.get()

        self.alpha_df = pd.concat(alpha_df).sort_index()

    def get_alpha(self, df):
        # logging.basicConfig(level=logging.DEBUG, filename='multiprocessing.log')

        code = df.index.get_level_values('code')[0]
        # print(f'Calculating alpha for {code}')
        try:
            term1 = - rank(delta(df[['return']], 3))
            term2 = correlation(df['adj_open'], df['adj_volume'], 10)

            return_df = pd.DataFrame(term1['return'] * term2, columns=['alpha'])
        except:
            return_df = pd.DataFrame()
        # logging.debug(f"Processing {return_df}")

        return return_df
