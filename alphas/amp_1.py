from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        # fill 0 open values
        df = df[df['open'] != 0]

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window):

        df['amp'] = 1- df['adj_high'] / df['adj_low']
        # v1
        df['alpha'] = -df[['amp']].unstack().rolling(window).std().stack()

        return df[['alpha']]