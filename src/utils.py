# src/utils.py
import time
import random
import logging

logger = logging.getLogger(__name__)


def jitter_sleep(base=1.0, max_sleep=60.0):
    s = min(max_sleep, base * (1 + random.random()))
    logger.debug('sleeping for %s', s)
    time.sleep(s)
