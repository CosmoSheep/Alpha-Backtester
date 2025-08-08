from .alpha_helpers import *
from multiprocessing import Pool
import pandas as pd
import statsmodels.api as sm


def data_prep(config):
	start_date = config['start_date']
	end_date = config['end_date']
	availabel_dates = get_available_dates(start_date, end_date)
	eff_start_date = min(availabel_dates)
	eff_end_date = max(availabel_dates)

	processed_path = data_processor_map['qishi_data']['wt_com']['processed_path']

	pkl_file_name = os.path.join(processed_path, \
					eff_start_date.strftime('%Y%m%d') + '_to_' + eff_end_date.strftime('%Y%m%d') + '.pkl')

	if not os.path.exists(pkl_file_name):
		df = batch_process('com', availabel_dates)
	else:
		df = load_pkl_file(pkl_file_name)

	univ = config['univ']
	df = filter_univ(df, univ, start_date, end_date)

	return df

def regression(df, xname, yname, date):
	# print(f'Regressing on code {code}')
	date_str = date.strftime("%Y%m%d")
	# v1
	# y = df.query(f'date == {date_str}')[['Gu']]
	# X = df.query(f'date == {date_str}')[['Gd']]
	y = df.query(f'date == {date_str}')[[yname]]
	X = df.query(f'date == {date_str}')[[xname]]
	X = sm.add_constant(X)  # adding a constant for the intercept
	model = sm.OLS(y, X).fit()
	coeffs = model.params.to_frame().T  # Append coefficient of market returns
	coeffs = coeffs.rename(columns={xname: 'beta'})
	coeffs.index = [date]
	coeffs.index.name = 'date'

	return coeffs

class alpha:
	def __init__(self, config):
		df = data_prep(config)
		xname = config['xname']
		yname = config['yname']
		self.alpha_score_df = self.get_alpha(df, xname, yname)

	def get_alpha(self, df, xname, yname):
		df.dropna(inplace=True)
		date_list = df.index.get_level_values('date').unique().to_list()
		tasks = ((df, xname, yname, date) for date in date_list)

		with Pool() as pool:
			coeffs = pool.starmap_async(regression, tasks)
			coeffs.wait()

		coeffs = coeffs.get()
		coeffs = pd.concat(coeffs).sort_index()

		df = df.reset_index().merge(coeffs, on='date', how='left')
		df['alpha'] = df[yname] - df[xname] * df['beta'] - df['const']
		df = df.set_index(['date', 'code'])

		# return df[['alpha']]

		# negtive e
		return -df[['alpha']]

