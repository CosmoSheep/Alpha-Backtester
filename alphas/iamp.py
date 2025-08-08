from .alpha_helpers import *
from backtester.utils.alpha_operators import *

class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)

        # fill 0 open values
        df = df[df['open'] != 0]

        self.alpha_score_df = self.get_alpha(df, config['window'])

    def get_alpha(self, df, window):
        # code = df.index.get_level_values('code')[0]
        # print(f'Calculating alpha for {code}')

        return_df = pd.DataFrame()

        # fiducial
        return_df['alpha'] = rank(((df['open'] - df['pre_close']) / df['pre_close']).groupby('date'))
        return return_df[['alpha']]

