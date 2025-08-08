from .alpha_helpers import *
import pandas as pd

class alpha:
    def __init__(self, date, config):
        self.alpha_score_df = self.get_alpha(date, config)

    def get_alpha(self, date, config):
        univ = config['univ']
        df = loader_1min_single('1min', date, univ)
        df = df.set_index(['date', 'time', 'code'])

        df['return'] = df['close'] / df['open'] - 1

        buy = df['return'].unstack() > 0
        sell = df['return'].unstack() < 0

        up = df['close'].unstack() > df['close'].unstack().iloc[-1]
        down = df['close'].unstack() < df['close'].unstack().iloc[-1]

        buy_up_vol_weight = df['volume'].unstack() * buy * up / (df['volume'].unstack() * buy * up).sum()
        sell_down_vol_weight = df['volume'].unstack() * sell * down / (df['volume'].unstack() * sell * down).sum()

        # buy to close
        # alpha = (buy_up_vol_weight * df['close'].unstack()).sum() \
        #              / df['close'].unstack().iloc[-1] - 1

        # sell to close
        alpha = (sell_down_vol_weight * df['close'].unstack()).sum() \
                     / df['close'].unstack().iloc[-1] - 1

        # buy turnover to close
        # alpha = (df['close'].unstack() * sell * down).sum() / (sell * down).sum() / df['close'].unstack().iloc[-1] - 1
        #
        new_df = pd.DataFrame({'alpha': alpha.to_numpy()}, index = df.reset_index('time').index.unique())

        return new_df