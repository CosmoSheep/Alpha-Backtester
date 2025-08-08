from multiprocessing import Pool
from loaders import *
from tools import *
from alpha_operators import *

class alpha:
    def __init__(self, config):
        params = config['params']
        df = data_prep(config)
        self.alpha_score_df = get_alpha_score(self.get_alpha, df, params)

        # self.df = loader_1min_daily('1min', start_date, end_date, ['close'], adjust = True)
        #
        # self.df = filter_univ(self.df, univ_name, start_date, end_date)
        #
        # self.df['return'] = self.df['adj_close'].groupby('code').pct_change()
        #
        # code_list = self.df.index.get_level_values('code').unique().to_list()
        # tasks = ((self.df.query(f'code == {i}'),) for i in code_list)
        # # print(len(code_list))
        #
        # with Pool() as pool:
        #     alpha_df = pool.starmap_async(self.get_alpha, tasks)
        #     alpha_df.wait()
        #
        # alpha_df = alpha_df.get()
        #
        # self.alpha_df = pd.concat(alpha_df).sort_index()

    def get_alpha(self, df, window):
        # logging.basicConfig(level=logging.DEBUG, filename='multiprocessing.log')

        code = df.index.get_level_values('code')[0]
        print(f'Calculating alpha for {code}')

        try:
            df_mom = delta(df[['adj_close']])
            bool_df = (ts_min(df_mom, window) > 0) | (ts_max(df_mom, window) < 0 )
            return_df = ~bool_df * (-df_mom) + bool_df * (df_mom)
            return_df.dropna(inplace=True)
            return_df.rename(columns={'adj_close': 'alpha'}, inplace=True)
        except:
            return_df = pd.DataFrame()

        return return_df
