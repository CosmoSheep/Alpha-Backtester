import numpy as np
import pandas as pd
from .loaders import *
from .path_manager import *
import importlib
from ..alphas import *
from ..alphas.alpha_helpers import *
from multiprocessing import Pool


class AlphaCalculator:

	def alpha_batch_calc(self, alpha_config_list):
		alpha_scores = {}
		for alpha_config_file in alpha_config_list:
			alpha_config = load_yaml(alpha_config_file)
			alpha_calculator = alpha_config['alpha_calculator']
			alpha_name = alpha_config['alpha_name']

			for config_name, config in alpha_config['configs'].items():
				if 'minute_alpha' in alpha_config and alpha_config['minute_alpha']:
					alpha_scores[f'{alpha_name}_{config_name}'] = self.minute_alpha_calc(alpha_name, alpha_calculator, config_name, config)
				else:
					alpha_scores[f'{alpha_name}_{config_name}'] = self.single_alpha_calc(alpha_name, alpha_calculator, config_name, config)

		return
		# return alpha_scores
	def single_alpha_calc(self, alpha_name, alpha_calculator, config_name, config):
		# TODO: dynamical importing isn't working
		# alpha_module = os.path.join(alpha_calc_path, f'{alpha_calculator}.py')
		# spec = importlib.util.spec_from_file_location(alpha_name, alpha_module)
		# module = importlib.util.module_from_spec(spec)
		# resolve relative import
		# module.__package__ = "backtester.alphas"
		# spec.loader.exec_module(module)
		# alpha_calc = module.alpha_calc

		alpha_calc = globals().get(alpha_calculator, None)
		df = alpha_calc.alpha(config).alpha_score_df
		df = df.dropna()

		date_list = df.index.get_level_values('date').unique().tolist()
		univ = config['univ']
		for date in date_list:
			self.save_alpha(df, date, alpha_name, config_name, univ)

		return df

	def daily_minute_alpha_calc(self, alpha_calculator, date, alpha_name, config_name, config):
		alpha_calculator = globals().get(alpha_calculator, None)
		df = alpha_calculator.alpha(date, config).alpha_score_df
		df = df.dropna()
		univ = config['univ']

		self.save_alpha(df, date, alpha_name, config_name, univ)

		return

	def minute_alpha_calc(self, alpha_name, alpha_calculator, config_name, config):

		start_date = config['start_date']
		end_date = config['end_date']

		date_list = get_available_dates(start_date, end_date)

		tasks = ((alpha_calculator, date, alpha_name, config_name, config) for date in date_list)

		with Pool() as pool:
			df = pool.starmap_async(self.daily_minute_alpha_calc, tasks)
			df.wait()
			result = df.get()

		print("Alpha calculation finished. Pool closed and joined, continuing execution...")
		return

		# df = df.get()

	def save_alpha(self, df, date, alpha_name, config_name, univ_name):
		print(f'Saving alpha {alpha_name} of date {date.strftime("%Y-%m-%d")}...')
		output_path = os.path.join(alpha_save_path, alpha_name, config_name)
		output_file = os.path.join(output_path, univ_name, date.strftime('%Y%m%d') + '.pkl')

		directory = os.path.dirname(output_file)
		if not os.path.exists(directory):
			os.makedirs(directory)

		daily_alpha_df = df.query('date == @date')

		save_pkl_file(output_file, daily_alpha_df)

		return

