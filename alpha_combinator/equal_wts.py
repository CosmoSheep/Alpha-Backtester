import numpy as np

class Combinator:
    def __init__(self, config):
        alpha_dict = config['alpha']
        num_alpha = len(alpha_dict)
        self.weights = np.ones(num_alpha) / num_alpha

