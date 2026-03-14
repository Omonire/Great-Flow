import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(name, log_file, level=logging.INFO):
    """Function to set up as many loggers as you want"""

    if not os.path.exists('logs'):
        os.makedirs('logs')

    handler = RotatingFileHandler(os.path.join('logs', log_file), maxBytes=10*1024*1024, backupCount=5)
    formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
    handler.setFormatter(formatter)

    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.addHandler(handler)

    # Also log to console for development
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger

# Create loggers for different system components
system_logger = setup_logger('system', 'system.log')
ai_logger = setup_logger('ai', 'ai_execution.log')
auth_logger = setup_logger('auth', 'auth.log')
service_logger = setup_logger('service', 'service.log')
