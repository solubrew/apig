# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@APIgeon@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid: ''
	name:
	description: >
	version: 0.0.0.0.0.0
	path: <[LEXIvrs]>
	outline:
	authority: document|this
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ===============================================================================||
from os.path import abspath, dirname, join
from sys import argv

# ===============================================================================||
import crow
crow.crowLoad('APIg', 'DELTA')

# ===============================================================================||
from apig.apig import APIg
from condor import condor
from ogma.logma import Logma
from squirl.squirl import SQuiRL

# ===============================================================================||
here = join(dirname(__file__), '')  # ||
log = False
logma = Logma(__name__)
# ===============================================================================||
pxcfg = join(abspath(here), '_data_', 'runMarketAPI.yaml')  # ||use default configuration

def runner(args):
	""""""
	print(f'ARGS {args}')
	logma.info(f"Args {args}")
	if args[1] == 'coingecko':
		spage = 1
		npages = 0
		config = condor.instruct(pxcfg).select('coingecko')
		apig = APIg('Coingecko', config)
		logma.info(f"APIg {apig}")
		links = ['exchanges', '?per_page={step}', '&page={page}']
		apig.buildEndPoint(links)
		paging = apig.pageEP(spage, npages, 250)
		logma.info(f'Page {paging}')
		store = SQuiRL()
		typpe = 'sonql'
		path = join('home', 'solubrew', 'DataWorkRepo', 'market.sqlite')
		name = 'market'
		store.setLocation(name, path, typpe)
		table = 'COINGECKO'
		next(store.collect(paging, table, name, False, typpe))

	elif args[1] == 'coinmarketcap':
		config = condor.instruct(pxcfg).select('coinmarketcap')
		APIg('CoinMarketCap', config)

	else:
		logma.info(f"{args[1]} Option not found")

if __name__ == '__main__':
	""""""
	logma.info(f'Start {argv}')
	runner(argv)
	logma.info('End')