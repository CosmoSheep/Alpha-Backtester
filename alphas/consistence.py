from .alpha_helpers import *

def data_prep(date, config):
    fields = config['input_fields']['1min']
    univ = config['univ']

    df = loader_1min_single('1min', date, univ, fields)

    fill_0_index = (df.drop(columns=['pre_close'])==0).all(axis=1)
    df.loc[fill_0_index, ['open', 'high', 'low', 'close']] = df.loc[fill_0_index, 'pre_close']

    coef = config['params']['coef']
    df['consistence'] = 0
    css_index = ((df['close'] - df['open']) / (df['high'] - df['low'])) > coef
    df.loc[css_index, 'consistence'] = 1

    return df


class alpha:
    def __init__(self, date, config):
        df = data_prep(date, config)

        self.alpha_score_df = self.get_alpha(date, df)

    def get_alpha(self, date, df):
        alpha = (df['volume'].unstack() / df['volume'].unstack().sum() \
                * df['consistence'].unstack())\
                .sum()\
                .rename('alpha').to_frame()

        alpha['date'] = date
        alpha = - alpha.reset_index().set_index(['date', 'code'])

        # v2 mean_zscore
        # alpha = - alpha.apply(lambda x: (x - x.mean()) / x.std()).abs()

        # v3 median_quantile
        alpha = alpha.apply(lambda x: (x - x.median()) / x.std())\
                         .abs()\
                         .rank(pct=True, ascending=False)
        return alpha
