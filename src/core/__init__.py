#!/usr/bin/python3

import os
import sys
import pathlib
import logging
from src.utils.logger import Logger
from src.utils.config import Configuration
from src.core.pitch_manager import PitchManager
from src.utils.pitch_shifting import SoundPitchShifting

__version__ = "2025.0.0"

# Absolute paths to working directory and executable file.
# These are needed when creating executable files for macOS and Windows.
workdir_path = pathlib.Path(__file__).parent.parent.resolve()
executable_path = pathlib.Path(os.path.dirname(sys.argv[0]))

logger_name = "PitchLogger"
# logging_dir = pathlib.Path(executable_path.parent, "pitch_logging")
logging_dir = pathlib.Path(executable_path, "pitch_logging")
log_file_name = "pitch_info_log.txt"
debug_log_file_name = "pitch_debug_log.txt"
# config_dir = pathlib.Path(executable_path.parent, "pitch_settings")
config_dir = pathlib.Path(executable_path, "pitch_settings")
config_file = "config.yaml"
config_default_file = pathlib.Path(workdir_path, "config_default.yaml")

# Create "static" objects.

# Configuration.
config = Configuration(logger_name=logger_name)
config.load_config(
    config_dir=config_dir,
    config_file=config_file,
    config_default_file=config_default_file,
)

# Logger.
logger = Logger(logger_name=logger_name)
logger.setup_rotating_log(
    logging_dir=logging_dir,
    log_name=log_file_name,
    debug_log_name=debug_log_file_name,
)
logger_name = logger.get_logger_name()
logger = logging.getLogger(logger_name)
logger.info("")
logger.info("Welcome to Pitch shifter")
logger.info("Version: " + __version__)
logger.info("========= ^ö^ ==========")
logger.info("")
logger.debug("Working directory path: " + str(workdir_path))
logger.debug("Executable path: " + str(executable_path))

# Basics.
pitch_manager = PitchManager(config, logger)

# Audio.
sound_pitch_shifting = SoundPitchShifting(logger_name=logger_name)
