from .alpha_helpers import *
import pandas as pd


def data_prep(config):
	start_date = config['start_date']
	end_date = config['end_date']
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	com_path = '/fs/scratch/PCON0003/osu10670/quant/Data/processed/alpha/com_e/Gdy_Gux/zz9999'

	pkl_file_name = os.path.join(com_path, \
					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')
	try:
		df = load_pkl_file(pkl_file_name)
	except:
		df = pd.DataFrame()
		for date in availabel_dates:
			file = os.path.join(com_path, date.strftime('%Y%m%d') + '.pkl')
			cur = load_pkl_file(file)
			df = pd.concat([df, cur])
		df = df.sort_index()

	univ = config['univ']
	df = filter_univ(df, univ, start_date, end_date)

	return df

class alpha:
	def __init__(self, config):
		df = data_prep(config)
		window = config['params']['window']

		self.alpha_score_df = self.get_alpha(df, window)

	def get_alpha(self, df, window = 20):
		new_df = df['alpha'].unstack()\
							.rolling(window=window, min_periods=window)\
							.mean().stack().rename('alpha').to_frame()

		return new_df