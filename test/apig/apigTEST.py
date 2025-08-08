# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name:
	description: >
	expirary: <[expiration]>
	version: <[Version]>
	authority: document|this
	security: sec|lvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*-
# =======================================================================||
from os.path import abspath, dirname, join
from sys import argv
import unittest
import pytest

# ===============================================================================||
from requests import Session
from pandas import DataFrame

# ===============================================================================||
import crow
crow.crowLoad('APIg', 'DELTA')

# ===============================================================================||
from apig import apig
from condor import condor
from ogma.logma import Logma

# ===============================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ===============================================================================||
pxcfg = join(abspath(here), '_data_', 'apigTEST.yaml')  # ||use default configuration

class Test_APIg(unittest.TestCase):
	""""""
	@classmethod
	def setup_class(cls):
		"""
		
		:return:
		"""
		service = 'Test'
		config = condor.instruct(pxcfg).override(None)
		cls.service = service
		cls.test_APIg = apig.APIg(service, config)
		cls.config = config
		return cls

	@classmethod
	def teardown_class(cls):
		"""
		:return:
		"""
		return

	@pytest.mark.order1
	def test_0_init(self):
		"""
		
		:return:
		"""
		assert isinstance(self.test_APIg.service, str), "Service is not a string"
		assert isinstance(self.test_APIg.config.dikt, dict), "Config Dikt is not a dictionary"
		assert self.test_APIg.api is None, "Api is not None"
		assert isinstance(self.test_APIg.websession, Session), "Websession is not a Session"
		assert isinstance(self.test_APIg.headers, dict), "Headers is not a dictionary"
		assert isinstance(self.test_APIg.store, dict), "Store is not a dictionary"
		assert self.test_APIg.store == {}, "Store is not an empty dictionary"
		assert isinstance(self.test_APIg.base_end_point, str)
		assert self.test_APIg.parameters is None
		assert self.test_APIg.links is None
		assert isinstance(self.test_APIg.end_point, str)
		assert self.test_APIg.df is None
	
	@pytest.mark.order2
	def test_1_buildEndPoint(self):
		"""

		:return:
		"""
		links = ['exchanges', '?per_page={step}', '&page={page}']
		self.test_APIg.buildEndPoint(links)
		assert isinstance(self.test_APIg.base_end_point, str), "Base End Point is not a string"
		assert self.test_APIg.base_end_point == 'https://api.coingecko.com/api/v3/', "Based end Not Correct"
		assert isinstance(self.test_APIg.parameters, dict), "Parameters are not a dictionary"
		assert isinstance(self.test_APIg.links, list), "Links are not a list"
		assert isinstance(self.test_APIg.end_point, str), "End Point is not a string"

	def test_2_getEP(self):
		"""
		
		:return:
		"""
		params = {'step': 0, 'page': 0}
		self.test_APIg.getEP(params)
		assert isinstance(self.test_APIg.df, DataFrame)
		logma.info(self.test_APIg.df)
		assert not self.test_APIg.df.empty, 'End Point Returned an Empty DataFrame'
		

	def test_3_pageEP(self):
		"""
		
		:return:
		"""
		page = self.test_APIg.pageEP(0, 0)
		next(page)
		assert isinstance(self.test_APIg.df, DataFrame)
		logma.info(self.test_APIg.df)
		assert not self.test_APIg.df.empty, 'End Point Returned an Empty DataFrame'

	def test_4_postEP(self):
		"""
		Uniswap Queries
		https://docs.uniswap.org/contracts/v2/reference/API/queries
		
		:return:
		"""
		# set endpoint url in here 'https://api.thegraph.com/subgraphs/api/[api-key]/[Subgraph you want to Query]'
		url = 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v2'
		# define query
		query = '''{
					 pairs(first: 1000, orderBy: reserveUSD, orderDirection: desc) {
					   id
					 }
					}'''
		response = self.test_APIg.postEP(url, query)
		if log: logma.info(type(response))
		if log: logma.info(response)
		assert response
		if log: logma.info(self.test_APIg.df)
		assert not self.test_APIg.df.empty

def test_buildR_URL():
	"""
	
	:return:
	"""
	links = []
	url = apig.buildR_URL(links)
	assert isinstance(url, str), f'Built URL is not a String {type(url)}'

def test_treeWalk():
	"""
	:return:
	"""
	tree = {'start_point': {'data': {'map': {'end_point': {'data': ['record']}}}}}
	links = ['start_point', 'data']
	stop = 'map'
	end_tree = apig.treeWalk(tree, links, stop)
	logma.info('Check End Tree Type')
	assert isinstance(end_tree, dict)
	logma.info('Match End Tree Content')
	assert end_tree == {'map': {'end_point': {'data': ['record']}}}

if __name__ == '__main__':
	unittest.main()

# ==============================Source Materials=================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||




















