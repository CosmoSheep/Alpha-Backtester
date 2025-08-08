from .alpha_helpers import *


def data_prep(config):
	start_date = config['start_date']
	end_date = config['end_date']
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	processed_path = data_processor_map['qishi_data']['com']['processed_path']

	pkl_file_name = os.path.join(processed_path, \
					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')

	if not os.path.exists(pkl_file_name):
		df = batch_process('com', availabel_dates)
	else:
		df = load_pkl_file(pkl_file_name)

	univ = config['univ']
	df = filter_univ(df, univ, start_date, end_date)

	return df


class alpha:
	def __init__(self, config):
		df = data_prep(config)
		window = config['params']['window']

		self.alpha_score_df = self.get_alpha(df, window)

	def get_alpha(self, df, window):
		# mean(Gu, 20d)
		# alpha = df['Gu'].unstack()\
		# 		.rolling(window).mean()\
		# 		.stack().rename('alpha').to_frame().dropna()

		# mean(Gd, 20d)
		alpha = df['Gd'].unstack()\
				.rolling(window).mean()\
				.stack().rename('alpha').to_frame().dropna()

		# mean(Gd - Gu, 20d)
		# alpha = (df['Gd'] - df['Gu']).unstack()\
		# 		.rolling(window).mean()\
		# 		.stack().rename('alpha').to_frame().dropna()

		return alpha
