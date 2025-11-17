#!/usr/bin/python3

import pathlib
import logging
import soundfile
import src.core as core


class PitchManager:
    """ """

    def __init__(self, config=None, logger=None, logger_name="DefaultLogger"):
        """ """
        self.config = config
        self.logger = logger
        if self.config == None:
            self.config = {}
        if self.logger == None:
            self.logger = logging.getLogger(logger_name)
        #
        self.clear()
        self.configure()

    def clear(self):
        """ """
        self.source_dir = "."
        self.source_file_list = []
        self.target_file_dict = {}
        self.source_dir = "."
        self.target_dir = "."

    def configure(self):
        """ """
        cnf = self.config
        self.pitch_factor = int(cnf.get("pitch.pitch_factor", 10))
        self.volume_percent = int(cnf.get("pitch.volume_percent", 50))
        self.steps_per_sec = int(cnf.get("pitch.steps_per_sec", 2000))
        self.overlap_factor = float(cnf.get("pitch.overlap_factor", 1.5))

    def create_source_file_list(self, source_dir="."):
        """ """
        self.source_dir = source_dir
        self.source_file_list = []
        source_path = pathlib.Path(self.source_dir)
        # Create empty source dir if not exists.
        if not source_path.exists():
            source_path.mkdir(parents=True)
            return self.source_file_list
        #
        wav_files = list(source_path.glob("**/*.wav"))
        wav_files.append(list(source_path.glob("**/*.Wav")))
        wav_files.append(list(source_path.glob("**/*.WAV")))
        for wav_file in wav_files:
            if wav_file:
                self.source_file_list.append(str(wav_file))
        self.logger.info("Sound source dir: " + str(source_path.resolve()))
        self.logger.info(
            "Number of sound files found: " + str(len(self.source_file_list))
        )
        self.source_file_list.sort()

    def create_target_file_list(self, target_dir=".", postfix="_PS10x"):
        """ """
        self.target_dir = target_dir
        self.target_file_dict = {}
        for source_file in self.source_file_list:
            # Directories.
            source_dir_path = pathlib.Path(self.source_dir)
            target_dir_path = pathlib.Path(target_dir)
            source_dir_absolute = str(source_dir_path.resolve())
            target_dir_absolute = str(target_dir_path.resolve())
            # Files.
            source_file_path = pathlib.Path(source_file)
            source_file_absolute = str(source_file_path.resolve())
            target_file_absolute = source_file_absolute.replace(
                source_dir_absolute, target_dir_absolute
            )
            # Add postfix.
            wav_name = source_file_path.stem
            wav_suffix = source_file_path.suffix
            source_filename = wav_name + wav_suffix
            target_filename = wav_name + postfix + wav_suffix
            target_file_absolute = target_file_absolute.replace(
                source_filename, target_filename
            )
            # Create dict.
            self.target_file_dict[source_file_absolute] = target_file_absolute

    def run_pitch_shift(self):
        """ """
        counter = 0
        for source_file, target_file in self.target_file_dict.items():

            # Create directory, if missing.
            parent_dir_path = pathlib.Path(target_file).parent
            if not parent_dir_path.exists():
                parent_dir_path.mkdir(parents=True)

            # Read sound from file.
            data, fs = soundfile.read(source_file)

            core.sound_pitch_shifting.setup(
                sampling_freq_in=fs,
                pitch_factor=self.pitch_factor,
                volume_percent=self.volume_percent,
                steps_per_sec=self.steps_per_sec,
                overlap_factor=self.overlap_factor,
            )

            # Convert sound.
            data_out = core.sound_pitch_shifting.calc_pitch_shifting(data)

            debug_info = ""
            debug_info += "Data length: " + str(len(data))
            debug_info += " Data-out length: " + str(len(data_out))
            debug_info += " Data max: " + str(abs(data).max())
            debug_info += " Data mean: " + str(abs(data).mean())
            debug_info += " Data-out max: " + str(abs(data_out).max())
            debug_info += " Data-out mean: " + str(abs(data_out).mean())
            self.logger.debug(debug_info)

            # Write sound to file.
            fs_out = int(fs / self.pitch_factor)
            data = soundfile.write(target_file, data=data_out, samplerate=fs_out)

            counter += 1
            debug_info += "File processed (" + str(counter) + ")"
            debug_info += ": " + str(target_file)
            self.logger.debug(debug_info)

        self.logger.info("Target directory: " + self.target_dir)
        self.logger.info("Number of files processed: " + str(counter))
