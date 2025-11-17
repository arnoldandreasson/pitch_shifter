#!/usr/bin/python3

import pathlib
import logging
import src.core as core


def main():
    """ """
    # Logger.
    logger_name = core.logger_name
    logger = logging.getLogger(logger_name)

    try:
        # Read config for source and target directories.
        cnf = core.config
        source_dir = cnf.get("directories.source_dir", "../test_source")
        target_dir = cnf.get("directories.target_dir", "../test_target")
        if (len(source_dir) > 0) and (source_dir[0] == "."):
            source_dir_path = pathlib.Path(core.executable_path, source_dir)
        else:
            source_dir_path = pathlib.Path(source_dir)
        source_dir = str(source_dir_path.resolve())
        if (len(target_dir) > 0) and (target_dir[0] == "."):
            target_dir_path = pathlib.Path(core.executable_path, target_dir)
        else:
            target_dir_path = pathlib.Path(target_dir)
        target_dir = str(target_dir_path.resolve())

        logger.info("Config directory used: " + str(core.config_dir))
        # logger.info("Source directory: " + str(source_dir))
        # logger.info("Target directory: " + str(target_dir))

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
