from multiprocessing import Pool
from loaders import *
from tools import *
from alpha_operators import *


class alpha:
    def __init__(self, univ_name, start_date, end_date):
        self.df = loader_1min_daily('1min', start_date, end_date, ['close', 'high', 'accvolume'], adjust = True)
        self.df['return'] = self.df['adj_close'].groupby('code').pct_change()

        self.df = filter_univ(self.df, univ_name, start_date, end_date)

        code_list = self.df.index.get_level_values('code').unique().to_list()
        tasks = ((self.df.query(f'code == {i}'),) for i in code_list)

        with Pool() as pool:
            alpha_df = pool.starmap_async(self.get_alpha, tasks)
            alpha_df.wait()

        alpha_df = alpha_df.get()

        self.alpha_df = pd.concat(alpha_df).sort_index()

    def get_alpha(self, df):
        code = df.index.get_level_values('code')[0]
        print(f'Calculating alpha for {code}')

        try:
            term1 = -1 * rank(delta(covariance(df['adj_high'], df['adj_volume'], 5)))
            term2 = rank(stm,ddev(df['adj_close'], 20))

            return_df = pd.DataFrame(term1 * term2, columns=['alpha'])
        except:
            return_df = pd.DataFrame()

        return return_df