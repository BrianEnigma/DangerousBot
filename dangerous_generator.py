#!/usr/bin/env python3

# System imports
import os
import random
import re
import subprocess
import tempfile

# Local imports
from local_settings import UPCOMING_DIR


class DangerousGenerator:
    BACKGROUND = 'dangerous.png'
    BACKGROUND_WIDTH = 768
    BACKGROUND_HEIGHT = 505
    RESIZE_MAX = 150

    def __init__(self):
        self._debug = False
        self._error_string = 'Unknown Error'
        self.word = ''
        self.image_file = ''
        self._debug_log = ''

    def set_debug(self, debug):
        self._debug = debug

    def get_debug_log(self):
        return self._debug_log

    def generate_one(self):
        self.word = ''
        self.image_file = ''
        try:
            png_files = [
                name for name in os.listdir(UPCOMING_DIR)
                if name.lower().endswith('.png')
                and not name.startswith('.')
                and os.path.isfile(os.path.join(UPCOMING_DIR, name))
            ]
        except FileNotFoundError:
            png_files = []
        self._debug_log += f"Found {len(png_files)} PNG files in {UPCOMING_DIR}\n"
        if not png_files:
            self._error_string = f"No PNG files in {UPCOMING_DIR}"
            return False
        # Try the files in random order until one renders.
        random.shuffle(png_files)
        for name in png_files:
            path = os.path.join(UPCOMING_DIR, name)
            noun = os.path.splitext(name)[0]
            self._debug_log += f"Using {path} as the image\n"
            try:
                result = self.generate_from_word_and_image(noun, path)
            except (subprocess.CalledProcessError, ValueError) as e:
                self._error_string = f"Unable to render {name}: {e}"
                result = False
            if result:
                self.word = noun
                if not self._debug:
                    os.remove(path)
                return True
            # Rename the file so that a bad image does not fail every later run.
            bad_path = path + '.BAD'
            os.rename(path, bad_path)
            self._debug_log += f"Renamed {path} to {bad_path}\n"
        return False

    def generate_from_word_and_image(self, word, image_filename):
        resized_item_filename = tempfile.mkstemp(suffix='.png')[1]
        self.do_resize(image_filename, resized_item_filename, DangerousGenerator.RESIZE_MAX)
        if self._debug:
            print("IMAGE AFTER RESIZE: %s" % resized_item_filename)
        width, height = self.get_dimensions(resized_item_filename)
        if self._debug:
            print("Image dimensions are %dx%d" % (width, height))
        x_offset = DangerousGenerator.BACKGROUND_WIDTH / 2 - width / 2
        y_offset = DangerousGenerator.BACKGROUND_HEIGHT - height - 100
        output_filename = tempfile.mkstemp(suffix='.png')[1]
        if self._debug:
            print("OUTPUT IMAGE: %s" % output_filename)
        # Composite the two images.
        command = "composite -geometry +%d+%d \"%s\" \"%s\" \"%s\"" % (
            x_offset, y_offset,
            resized_item_filename,
            DangerousGenerator.BACKGROUND,
            output_filename
        )
        if self._debug:
            print(command)
        subprocess.check_output(command, shell=True)
        if not self._debug:
            os.remove(resized_item_filename)
        if not os.path.isfile(output_filename):
            self._error_string = "No output file when annotating text."
            return False
        if os.stat(output_filename).st_size <= 0:
            self._error_string = "Empty file when compositing images."
            return False
        # Add the text
        command = "convert \"%s\" -fill white -font ./Emulogic.ttf -pointsize 25 -gravity north -annotate +0+92 \"IT'S DANGEROUS TO GO\\nALONE! TAKE THIS\\n%s.\" \"%s\"" % (
            output_filename,
            re.sub('[^A-Za-z0-9 ]', ' ', word),
            output_filename
        )
        if self._debug:
            print(command)
        subprocess.check_output(command, shell=True)
        if not os.path.isfile(output_filename):
            self._error_string = "No output file when annotating text."
            return False
        if os.stat(output_filename).st_size <= 0:
            self._error_string = "Empty file when annotating text."
            return False
        self.image_file = output_filename
        return True

    def get_image_mime_type(self):
        return 'image/png'

    def get_noun(self):
        return self.word

    def get_image_path(self):
        return self.image_file

    def get_error(self):
        return self._error_string

    def do_resize(self, input_filename, output_filename, max_size):
        command = "convert \"%s\" -resize %dx%d \"%s\"" % (input_filename, max_size, max_size, output_filename)
        if self._debug:
            print(command)
        subprocess.check_output(command, shell=True)

    def get_dimensions(self, image_filename):
        command = "convert \"%s\" -format \"%%wx%%h\" info:" % image_filename
        if self._debug:
            print(command)
        dimensions = subprocess.check_output(command, shell=True)
        dimensions = dimensions.decode('UTF-8')
        dimensions = str.split(dimensions, 'x')
        dimensions = [int(x) for x in dimensions]
        return dimensions
