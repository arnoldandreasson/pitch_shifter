#!/usr/bin/python3

import numpy
import scipy.signal
import scipy.interpolate
import logging


class SoundPitchShifting(object):
    """
    For audio feedback by using Pitch shifting.
    Simple time domain implementation by using overlapped
    windows and the Kaiser window function.
    """

    def __init__(self, logger_name="DefaultLogger"):
        """ """
        self.logger = logging.getLogger(logger_name)
        self.clear()

    def clear(self):
        """ """
        self.sampling_freq_in = None
        self.sampling_freq_out = None
        self.volume = None
        self.pitch_div_factor = None
        self.hop_out_length = None
        self.hop_in_length = None
        self.kaiser_beta = None
        self.window_size = None

    def setup(
        self,
        sampling_freq_in,
        pitch_factor=10,
        volume_percent=50,
        steps_per_sec=2000,
        overlap_factor=1.5,
    ):
        """ """
        self.sampling_freq_in = int(sampling_freq_in)
        self.pitch_div_factor = int(float(pitch_factor))
        self.sampling_freq_out = int(self.sampling_freq_in / pitch_factor)
        self.volume = float((float(volume_percent) / 100.0) * 1.0)
        self.steps_per_sec = int(steps_per_sec)
        self.overlap_factor = overlap_factor

        self.calc_params()

    def calc_params(self):
        """ """
        try:
            # Calculated parameters.
            self.hop_out_length = int(
                self.sampling_freq_in / self.steps_per_sec / self.pitch_div_factor
            )
            self.hop_in_length = int(self.hop_out_length * self.pitch_div_factor)
            # Buffers.
            buffer_in_overlap_factor = float(self.overlap_factor)
            kaiser_beta = int(self.pitch_div_factor * 0.8)
            self.window_size = int(self.hop_in_length * buffer_in_overlap_factor)
            self.window_function = numpy.kaiser(self.window_size, beta=kaiser_beta)

            # For debug.
            debug_info = "Pitch:"
            debug_info += " freq_in: " + str(self.sampling_freq_in)
            debug_info += " freq_out: " + str(self.sampling_freq_out)
            debug_info += " volume: " + str(self.volume)
            debug_info += " pitch_factor: " + str(self.pitch_div_factor)
            debug_info += " hop_out_length: " + str(self.hop_out_length)
            debug_info += " hop_in_length: " + str(self.hop_in_length)
            debug_info += " kaiser_beta: " + str(kaiser_beta)
            debug_info += " window_size: " + str(self.window_size)
            self.logger.debug(debug_info)

        except Exception as e:
            self.logger.error("Pitch - calc_params: " + str(e))

    def calc_pitch_shifting(self, buffer_in):
        """ """
        try:
            buffer_in_length = len(buffer_in)
            buffer_out_length = int(buffer_in_length / self.pitch_div_factor)
            buffer_out = numpy.zeros(buffer_out_length, dtype=numpy.float32)

            # Add overlaps on pitch shifting_buffer. Window function is applied on "part".
            start_in_pos = 0
            end_in_pos = start_in_pos + self.window_size
            start_out_pos = 0
            end_out_pos = start_out_pos + self.window_size
            while end_in_pos <= buffer_in_length:
                part = (
                    buffer_in[start_in_pos:end_in_pos]
                    * self.window_function
                    * self.volume
                )
                if end_out_pos <= buffer_out_length:
                    buffer_out[start_out_pos:end_out_pos] += part
                else:
                    break
                # Increment.
                start_in_pos += self.hop_in_length
                end_in_pos = start_in_pos + self.window_size
                start_out_pos += self.hop_out_length
                end_out_pos = start_out_pos + self.window_size

            return buffer_out

        except Exception as e:
            self.logger.debug("Pitch - Exception in calc_pitch_shifting: " + str(e))

        return []  # Failed.
