from .tools import *
from .alpha_operators import *

def rank_demean(alpha_score):
    rank_df = rank(alpha_score)

    rank_demean = rank_df - rank_df.mean()
    rank_demean[rank_demean > 0] = rank_demean[rank_demean > 0] / rank_demean[rank_demean > 0].sum()
    rank_demean[rank_demean < 0] = - rank_demean[rank_demean < 0] / rank_demean[rank_demean < 0].sum()
    rank_demean = rank_demean.rename(columns = {'alpha': 'weight'})

    return rank_demean

