from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        df = df[df['open'] != 0]

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window=1):

        df['alpha'] = (2 * (df['adj_high'] - df['adj_low']) \
                      - abs(df['adj_close'] - df['adj_open']))\
                    / df['turover']

        return df[['alpha']]