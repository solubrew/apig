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
from apig.apig import APIg
from condor import condor
from ogma.logma import Logma

# ===============================================================================||
here = join(dirname(__file__), '')  # ||
log = False
logma = Logma(__name__)
# ===============================================================================||
pxcfg = join(abspath(here), '_data_', 'apig.yaml')  # ||use default configuration

def run(args):
	""""""
	apig = APIg()

if __name__ == '__main__':
	""""""
	run(argv)