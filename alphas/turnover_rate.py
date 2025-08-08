from .alpha_helpers import *


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window):

        df['rate'] = df['turover'] / df['neg_mkt_val']
        df['alpha'] = df['rate'].unstack().rolling(window).mean().stack()

        return -df[['alpha']]