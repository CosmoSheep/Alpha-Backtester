from .alpha_helpers import *
import pandas as pd

class alpha:
    def __init__(self, date, config):
        self.alpha_score_df = self.get_alpha(date, config)

    def get_alpha(self, date, config):
        univ = config['univ']
        df = loader_1min_single('1min', date, univ)
        # df = df.set_index(['date', 'time', 'code'])

        df['return'] = df['close'] / df['open'] - 1

        buy = df['return'].unstack() > 0
        sell = df['return'].unstack() < 0

        up = df['close'].unstack() > df['close'].unstack().iloc[-1]
        down = df['close'].unstack() < df['close'].unstack().iloc[-1]

        # buy to close
        # alpha = (df['close'].unstack() * buy * up).sum() / (buy * up).sum() / df['close'].unstack().iloc[-1] - 1

        # buy to close v290
        # alpha = (df['close'].unstack() * buy * up / df['close'].unstack().iloc[-1]).sum() \
        #         - (buy * up).sum()

        # sell to close
        alpha = (df['close'].unstack() * sell * down / df['close'].unstack().iloc[-1]).sum() \
                - (sell * down).sum()

        # buy turnover to close
        # alpha = (df['close'].unstack() * sell * down).sum() / (sell * down).sum() / df['close'].unstack().iloc[-1] - 1

        new_df = pd.DataFrame({'alpha': alpha.to_numpy()}, index = df.reset_index('time').index.unique())

        return new_df