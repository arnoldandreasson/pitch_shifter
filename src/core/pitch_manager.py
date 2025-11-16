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

    def configure(self):
        """ """
        cnf = self.config
        self.pitch_factor = int(cnf.get("pitch.pitch_factor", 10))
        self.volume_percent = int(cnf.get("pitch.volume_percent", 50))
        self.steps_per_sec = int(cnf.get("pitch.steps_per_sec", 2000))
        self.overlap_factor = int(cnf.get("pitch.overlap_factor", 1.5))

    def create_source_file_list(self, source_dir="."):
        """ """
        self.source_dir = source_dir
        self.source_file_list = []
        source_path = pathlib.Path(self.source_dir)
        wav_files = list(source_path.glob("**/*.wav"))
        wav_files.append(list(source_path.glob("**/*.Wav")))
        wav_files.append(list(source_path.glob("**/*.WAV")))
        for wav_file in wav_files:
            if wav_file:
                self.source_file_list.append(str(wav_file))
        print("DEBUG: source length:", len(self.source_file_list))
        self.source_file_list.sort()

    def create_target_file_list(self, target_dir=".", postfix="_PS10x"):
        """ """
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

            print("Data length: " + str(len(data)))
            print("Data-out length: " + str(len(data)))
            print("Data max: " + str(abs(data).max()))
            print("Data mean: " + str(abs(data).mean()))
            print("Data-out max: " + str(abs(data_out).max()))
            print("Data-out mean: " + str(abs(data_out).mean()))

            # Write sound to file.
            fs_out = int(fs / self.pitch_factor)
            data = soundfile.write(target_file, data=data_out, samplerate=fs_out)

            counter += 1
            print("File processed (", str(counter), ")")
            print("Source: ", str(source_file))
            print("Target: ", str(target_file))
