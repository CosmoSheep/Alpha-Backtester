from .alpha_helpers import *
import statsmodels.api as sm
import numpy as np


def regression(df, date):
    # print(f'Regressing on code {code}')
    date_str = date.strftime("%Y%m%d")
    y = df.query(f'date == {date_str}')[['log_score']]
    X = df.query(f'date == {date_str}')[['log_neg_mkt_val']]
    X = sm.add_constant(X)  # adding a constant for the intercept
    model = sm.OLS(y, X).fit()
    coeffs = model.params.to_frame().T  # Append coefficient of market returns
    coeffs = coeffs.rename(columns={'log_neg_mkt_val': 'beta'})
    coeffs.index = [date]
    coeffs.index.name = 'date'
    return coeffs


class alpha:
    def __init__(self, config):
        # params = config['params']
        df = data_prep(config, adjust=True)
        window = config['params']['window']

        df = df[df['open'] != 0]

        self.alpha_score_df = self.get_alpha(df, window)

    def get_alpha(self, df, window=1):

        df['high_window'] = df['adj_high'].unstack()\
                                   .rolling(window=window)\
                                   .max()\
                                   .stack()
        df['low_window'] = df['adj_low'].unstack()\
                                 .rolling(window=window)\
                                 .min()\
                                 .stack()

        df['turover_window'] = df['turover']\
                                .unstack()\
                                .rolling(window=window)\
                                .mean()\
                                .stack()


        df['log_score'] = np.log((df['high_window'] - df['low_window']) / df['turover_window'])
        df['log_neg_mkt_val'] = np.log(df['neg_mkt_val'])

        date_list = df.index.get_level_values('date').unique().to_list()
        tasks = ((df[['log_score', 'log_neg_mkt_val']], date) for date in date_list)

        with Pool() as pool:
            coeffs = pool.starmap_async(regression, tasks)
            coeffs.wait()

        coeffs = coeffs.get()
        coeffs = pd.concat(coeffs).sort_index()

        df = df.reset_index().merge(coeffs, on='date', how='left')

        df['alpha'] = np.exp(df['log_score'] - df['log_neg_mkt_val'] * df['beta'] - df['const'])
        df = df.set_index(['date', 'code'])
        return df[['alpha']]