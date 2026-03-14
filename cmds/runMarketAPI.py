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
from typing import List, Optional

# ===============================================================================||
from condor import condor
from ogma.logma import Logma

from apig.apig import APIg

# ===============================================================================||
here = join(dirname(__file__), '')  # ||
log = False
logma = Logma(__name__)
# ===============================================================================||
pxcfg = join(abspath(here), '_data_', 'runMarketAPI.yaml')  # ||use default configuration


def runner(args: Optional[List[str]] = None) -> None:
    """Run market API based on provider."""
    if args is None:
        args = []
    logma.info("Args %s", args)
    if len(args) < 2:
        logma.info("No provider specified")
        return

    provider = args[1]

    if provider == 'coingecko':
        spage = 1
        npages = 0
        config = condor.instruct(pxcfg).select('coingecko')
        apig_obj = APIg('Coingecko', config)
        logma.info("APIg %s", apig_obj)
        links = ['exchanges', '?per_page={step}', '&page={page}']
        apig_obj.build_end_point(links)
        logma.info("Built endpoint with links: %s", links)

    elif provider == 'coinmarketcap':
        config = condor.instruct(pxcfg).select('coinmarketcap')
        apig_obj = APIg('CoinMarketCap', config)
        logma.info("APIg %s", apig_obj)

    else:
        logma.info("%s Option not found", provider)


if __name__ == '__main__':
    logma.info("Start %s", argv)
    runner(argv)
    logma.info("End")
