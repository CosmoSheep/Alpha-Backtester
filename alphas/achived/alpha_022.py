from multiprocessing import Pool
from loaders import *
from tools import *
from alpha_operators import *
from alphas.alpha_helpers import *



class alpha:
    def __init__(self, config):
        self.config = config


        df = data_prep(config)
        self.alpha_df = get_alpha_score(self.get_alpha, df, params)

        # self.start_date = config['start_date']
        # self.end_date = config['end_date']
        # self.univ_list = config['univ_list']
        #
        # self.df = loader_1min_daily('1min', self.start_date, self.end_date, ['close', 'high', 'volume'], adjust = True)
        # self.df['return'] = self.df['adj_close'].groupby('code').pct_change()
        #
        # for univ_name in self.univ_list:
        #     self.df = filter_univ(self.df, univ_name, start_date, end_date)
        #
        #     code_list = self.df.index.get_level_values('code').unique().to_list()
        #     tasks = ((self.df.query(f'code == {i}'),) for i in code_list)
        #
        #     with Pool() as pool:
        #         alpha_df = pool.starmap_async(self.get_alpha, tasks)
        #         alpha_df.wait()
        #
        #     alpha_df = alpha_df.get()
        #
        # self.alpha_df = pd.concat(alpha_df).sort_index()

    def get_alpha(self, df):
        code = df.index.get_level_values('code')[0]
        print(f'Calculating alpha for {code}')

        try:
            term1 = -1 * delta(correlation(df['adj_high'], df['adj_volume'], 5))
            term2 = rank(stddev(df['adj_close'], 20))

            return_df = pd.DataFrame(term1 * term2, columns=['alpha'])
        except:
            return_df = pd.DataFrame()

        return return_df

