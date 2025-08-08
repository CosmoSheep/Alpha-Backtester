from .tools import *
from .path_manager import *
from ..alpha_combinator import *
import numpy as np

class AlphaCombinator:
    def __init__(self, config):

        self.method = config['method']

        self.comb_alpha_df = self.combine_alpha(config, self.method)

    def combine_alpha(self, config, method = 'GramSchmidt'):
        combinator = globals().get(method, None).Combinator(config)
        # weights = combinator.weights
        combined_alpha = combinator.combined_alpha

        return combined_alpha










