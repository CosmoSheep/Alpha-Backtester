import numpy as np
from .utils import *

class Combinator:
    def __init__(self, config):
        df, X, y = self.data_prep(config['alpha'], config['lag'])

        self.Q, self.R, self.weights = self.fit(X, y)
        self.combined_alpha = pd.DataFrame({'alpha': X.dot(self.weights.T)}, index = df.index,)

    def fit(self, X, y):
        Q, R = self.Gram_Schmidt(X)
        beta = self.GS_regression(X, y)

        return Q, R, beta

    def data_prep(self, alpha_dict, lag = -2):
        alpha_df = load_alpha(alpha_dict)
        ret_df = load_ret(lag)

        alpha_df_standardized = standardizer(alpha_df)

        df = alpha_df_standardized.merge(ret_df, on = ['date', 'code'], how = 'inner')
        X = df.drop(columns = ['return']).to_numpy()
        y = df['return'].to_numpy()

        return df, X, y
    def Gram_Schmidt(self, X):
        # can also use np.linalg.qr(X)
        n, p = X.shape
        Q = np.zeros((n, p))
        R = np.zeros((p, p))

        for j in range(p):
            v = X[:, j]
            for i in range(j):
                R[i, j] = np.dot(Q[:, i], X[:, j])
                v = v - R[i, j] * Q[:, i]
            R[j, j] = np.linalg.norm(v)
            Q[:, j] = v / R[j, j]

        return Q, R

    def GS_regression(self, X, y):
        Q, R = self.Gram_Schmidt(X)

        beta = np.linalg.inv(R).dot(Q.T).dot(y)

        return beta