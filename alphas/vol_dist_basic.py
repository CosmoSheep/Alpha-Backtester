from .alpha_helpers import *
import pandas as pd

class alpha:
    def __init__(self, date, config):
        self.alpha_score_df = self.get_alpha(date, config)

    def get_alpha(self, date, config):
        univ = config['univ']
        agg_func = config['agg_func']
        df = loader_1min_single('1min', date, univ)

        # v1
        score = (df['volume'].unstack() / df['volume'].unstack().sum()).agg(agg_func)


        raw_score = pd.DataFrame({'alpha': score.to_numpy()}, index = df.reset_index('time').index.unique())
        alpha = - raw_score.apply(lambda x: (x - x.mean()) / x.std()).abs()
        # alpha = alpha.apply(lambda x: (x - x.median()) / x.std())\
        #              .abs()\
        #              .rank(pct=True, ascending=False)

        # rank alpha
        # alpha = alpha.rank(pct=True)

        return alpha