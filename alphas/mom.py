from .alpha_helpers import *
from backtester.utils.alpha_operators import *

class alpha:
    def __init__(self, config):
        params = config['params']
        df = data_prep(config)

        grouped_df = df.groupby('code')

        self.alpha_score_df = self.get_alpha(grouped_df, params)

    def get_alpha(self, grouped_df, window):
        # code = df.index.get_level_values('code')[0]
        # print(f'Calculating alpha for {code}')
        shift = window - 1
        try:
            return_df = delta(grouped_df, shift) / grouped_df.shift(shift)
            # return_df.dropna(inplace=True)
            print(return_df.loc['20180109'])
            return_df.rename(columns={'adj_close': 'alpha'}, inplace=True)
        except:
            return_df = pd.DataFrame()

        return return_df[['alpha']]
