#!/usr/bin/python3

import logging
import src.core as core


def main():
    """ """
    # Logger.
    logger_name = core.logger_name
    logger = logging.getLogger(logger_name)

    try:
        # Read config.
        cnf = core.config
        source_dir = cnf.get("directories.source_dir", "../test_source")
        target_dir = cnf.get("directories.target_dir", "../test_target")

        # Run pitch_manager.
        logger.debug("Pitch shifter - main. Execute.")
        core.pitch_manager.create_source_file_list(source_dir=source_dir)
        core.pitch_manager.create_target_file_list(target_dir=target_dir)
        core.pitch_manager.run_pitch_shift()

        logger.debug("Pitch shifter - main. Finished.")

    except Exception as e:
        message = "Pitch shifter - main. Exception: " + str(e)
        logger.error(message)


if __name__ == "__main__":
    """ """
    main()
