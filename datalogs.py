import logging
import os

def setup_logger():
    logger = logging.getLogger('load_balancer')
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.FileHandler('load_balancer.log')
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger
