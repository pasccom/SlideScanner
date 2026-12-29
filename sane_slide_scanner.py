# Copyright 2026 Pascal COMBES <pascom@orange.fr>
#
# This file is part of SlideScanner.
#
# SlideScanner is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# SlideScanner is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with SlideScanner. If not, see <http://www.gnu.org/licenses/>

import os
import sane
import time
import argparse
import gettext

from warnings import warn as warning
from abc import abstractmethod

# Generate .po files:
# $ mv lang/fr/LC_MESSAGES/sane_slide_scanner.po lang/fr/LC_MESSAGES/sane_slide_scanner.po.bak
# $ mv lang/en/LC_MESSAGES/sane_slide_scanner.po lang/en/LC_MESSAGES/sane_slide_scanner.po.bak
# $ xgettext sane_slide_scanner.py -o lang/fr/LC_MESSAGES/sane_slide_scanner.po
# $ xgettext sane_slide_scanner.py -o lang/en/LC_MESSAGES/sane_slide_scanner.po
# Compile .po files into .mo files:
# $ msgfmt lang/fr/LC_MESSAGES/sane_slide_scanner.po -o lang/fr/LC_MESSAGES/sane_slide_scanner.mo
# $ msgfmt lang/en/LC_MESSAGES/sane_slide_scanner.po -o lang/en/LC_MESSAGES/sane_slide_scanner.mo

try:
    lang = os.getenv('LANG', 'en_US.UTF-8')
    t = gettext.translation('sane_slide_scanner', os.path.join(os.path.abspath(os.path.dirname(__file__)), 'lang'), languages=[lang])
    _ = t.gettext
except Exception as e:
    print(f'Error: {e}!')
    def _(text):
        return text


"""
    (0, '', 'Number of options', '', 1, 0, 4, 4, None),
    (1, '', 'Scan mode', '', 5, 0, 0, 0, None),
    (2, 'mode', 'Scan mode', 'Selects the scan mode (e.g., lineart, monochrome, or color).', 3, 0, 12, 5, ['Color', '12bit Color']),
    (3, 'resolution', 'Scan resolution', 'Sets the resolution of the scanned image.', 1, 4, 4, 5, (100, 2820, 1)),
    (4, 'speed', 'Scan speed', 'Determines the speed at which the scan proceeds.', 1, 0, 4, 5, (0, 4, 1)),
    (5, 'preview', 'Preview', 'Request a preview-quality scan.', 0, 0, 4, 5, None),
    (6, 'source', 'Scan source', 'Selects the scan source (such as a document-feeder).', 3, 0, 7, 5, ['Normal']),
    (7, '', 'Geometry', '', 5, 0, 0, 64, None),
    (8, 'tl-x', 'Top-left x', 'Top-left x position of scan area.', TYPE_FIXED, UNIT_MM, 4, CAP_SOFT_SELECT | CAP_SOFT_DETECT, (0.0, 24.0, 0.0)),
    (9, 'tl-y', 'Top-left y', 'Top-left y position of scan area.', TYPE_FIXED, UNIT_MM, 4, CAP_SOFT_SELECT | CAP_SOFT_DETECT, (0.0, 36.0, 0.0)),
    (10, 'br-x', 'Bottom-right x', 'Bottom-right x position of scan area.', TYPE_FIXED, UNIT_MM, 4, CAP_SOFT_SELECT | CAP_SOFT_DETECT, (0.0, 24.0, 0.0)),
    (11, 'br-y', 'Bottom-right y', 'Bottom-right y position of scan area.', TYPE_FIXED, UNIT_MM, 4, CAP_SOFT_SELECT | CAP_SOFT_DETECT, (0.0, 36.0, 0.0)),
    (12, 'overscan-top', 'Overscan top', 'The top overscan controls the additional area to scan before the paper is detected.', 2, 3, 4, 37, (0.0, 4.0, 0.0)),
    (13, 'overscan-bottom', 'Overscan bottom', 'The bottom overscan controls the additional area to scan after the paper end is detected.', 2, 3, 4, 37, (0.0, 4.0, 0.0)),
    (14, 'background-lines', 'Background raster lines', 'The background raster controls the additional background lines to scan before the paper is feed through the scanner.', 1, 1, 4, 37, (0, 50, 0)),
    (15, '', 'Enhancement', '', 5, 0, 0, 0, None),
    (16, 'brightness', 'Brightness', 'Controls the brightness of the acquired image.', 2, 5, 4, 5, (-100.0, 100.0, 1.0)),
    (17, 'contrast', 'Contrast', 'Controls the contrast of the acquired image.', 2, 5, 4, 5, (-100.0, 100.0, 1.0)),
    (18, 'quality-scan', 'Quality scan', 'Turn on quality scanning (slower but better).', 0, 0, 4, 5, None),
    (19, 'quality-cal', 'Quality calibration', 'Do a quality white-calibration', 0, 0, 4, 5, None),
    (20, 'gamma-table', 'Image intensity', 'Gamma-correction table.  In color mode this option equally affects the red, green, and blue channels simultaneously (i.e., it is an intensity gamma table).', 1, 0, 1024, 37, (0, 255, 0)),
    (21, 'red-gamma-table', 'Red intensity', 'Gamma-correction table for the red band.', 1, 0, 1024, 5, (0, 255, 0)),
    (22, 'green-gamma-table', 'Green intensity', 'Gamma-correction table for the green band.', 1, 0, 1024, 5, (0, 255, 0)),
    (23, 'blue-gamma-table', 'Blue intensity', 'Gamma-correction table for the blue band.', 1, 0, 1024, 5, (0, 255, 0)),
    (24, 'exposure', 'Exposure', 'Manual exposure adjustment.', 1, 5, 4, 5, (0, 1000, 1)),
    (25, 'infra-red', 'Infrared scan', 'Perform infrared scan', 0, 0, 4, 5, None),
    (26, 'multi-sample', 'Multi-sample', 'Enable multi-sample scan mode.', 0, 0, 4, 5, None),
    (27, '', 'Miscellaneous', '', 5, 0, 0, 0, None),
    (28, 'frame', 'Number of the frame to scan', 'Selects the number of the frame to scan', TYPE_INT, UNIT_NONE, 4, 5, (1, 1, 1)),
    (29, 'power-save-time', 'Power save timer control', "Allows control of the scanner's power save timer, dimming or turning off the light.", 1, 0, 4, 5, None),
    (30, 'message', 'Message text from the scanner', 'This text contains device specific options controlled by the user on the scanner hardware.', 3, 0, 129, 68, None),
    (31, 'nvram-values', 'Obtain NVRAM values', "Allows access obtaining the scanner's NVRAM values as pretty printed text.", 3, 0, 1024, 100, None),
    (32, 'paper-length', 'Use paper length', 'Newer scanners can utilize this paper length to detect double feeds. However some others (DM152) can get confused during media flush if it is set.', 0, 0, 4, 101, None),
    (33, 'flip-page', 'Flip document after duplex scanning', "Tells page-flipping document scanners to flip the paper back to its original orientation before dropping it in the output tray.  Turning this off might make scanning a little faster if you don't care about manually flipping the pages afterwards.", 0, 0, 4, 117, None),
    (34, '', 'Installed options', '', 5, 0, 0, 0, None),
    (35, 'adf-installed', 'ADF installed', 'ADF option is detected as installed.', 0, 0, 4, 68, None),
    (36, 'lightbox-installed', 'Lightbox installed', 'Lightbox option is detected as installed.', 0, 0, 4, 68, None)

    ('color', 1, (104, 177), 8, 312)  None  6,0 24,30 => 18x30
    ('color', 1, (140, 212), 8, 420)  None  0,0 24,36 => 24x36
    ('color', 1, (92, 141), 8, 276)   100   6,0 24,30 => 18x30
    ('color', 1, (140, 212), 8, 420)  150   6,0 24,30 => 18x30
    ('color', 1, (188, 283), 8, 564)  200   6,0 24,30 => 18x30
    ('color', 1, (664, 999), 8, 1992) 705   0,0 24,36 => 24x36
    (mode, ?, (cols, lines), depth, bytes_per_line)
"""

class MockImage:
    def __init__(self):
        pass

    def rotate(self, angle, expand=True):
        return self

    def save(self, fileName):
        print(f"Dry run: image.save({fileName})")

class SaneDevice:
    def __init__(self, devName, devVendor, devModel, devType):
        self.name = devName
        self.vendor = devVendor
        self.model = devModel
        self.type = devType

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False

    @abstractmethod
    def open(self):
        pass

    @abstractmethod
    def close(self):
        pass

    @abstractmethod
    def start(self):
        pass

    @abstractmethod
    def snap(self):
        pass

    @abstractmethod
    def cancel(self):
        pass


class MockSaneDevice(SaneDevice):
    def __init__(self):
        super().__init__("avision", "Pascom", "mock", "film scanner")
        self.__dev = {
            'frame': 1,
            'exposure': 125,
            'resolution': 2820,
        }

    def __getattr__(self, name):
        if name in ['frame', 'exposure', 'resolution']:
            print(f"Dry run: dev.{name}")
            return self.__dev[name]
        else:
            super().__getattr__(name)

    def __setattr__(self, name, value):
        if name in ['frame', 'exposure', 'resolution']:
            print(f"Dry run: sane.{name} = {value}")
            self.__dev[name] = value
        else:
            super().__setattr__(name, value)

    def open(self):
        print(f"Dry run: sane.open({self.name})")

    def close(self):
        print(f"Dry run: dev.close({self.name})")

    def start(self):
        print(f"Dry run: dev.start({self.name})")

    def snap(self):
        print(f"Dry run: dev.snap({self.name})")
        return MockImage()

    def cancel(self):
        print(f"Dry run: dev.cancel({self.name})")


class RealSaneDevice(SaneDevice):
    def __init__(self, devName, devVendor, devModel, devType):
        super().__init__(devName, devVendor, devModel, devType)
        self.__dev = None

    def __getattr__(self, name):
        if name in ['frame', 'exposure', 'resolution']:
            if self.__dev is None:
                raise AttributeError(f"Device {self.name} is not open")
            return getattr(self.__dev, name)
        else:
            return super().__getattr__(name)

    def __setattr__(self, name, value):
        if name in ['frame', 'exposure', 'resolution']:
            if self.__dev is None:
                raise AttributeError(f"Device {self.name} is not open")
            setattr(self.__dev, name, value)
        else:
            super().__setattr__(name, value)

    def open(self):
        self.__dev = sane.open(self.name)

    def close(self):
        if self.__dev is not None:
            self.__dev.close()

    def start(self):
        if self.__dev is not None:
            self.__dev.start()

    def snap(self):
        if self.__dev is not None:
            return self.__dev.snap()

    def cancel(self):
        if self.__dev is not None:
            self.__dev.cancel()


class Sane:
    def __init__(self, dryRun):
        self.__dryRun = dryRun

    def __enter__(self):
        self.init()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.exit()
        return False

    def init(self):
        if self.__dryRun:
            print("Dry run: sane.init()")
        else:
            sane.init()

    def exit(self):
        if self.__dryRun:
            print("Dry run: sane.exit()")
        else:
            sane.exit()

    def get_devices(self, localOnly=True):
        if self.__dryRun:
            print(f"Dry run: sane.get_devices(localOnly={localOnly})")
            yield MockSaneDevice()
        else:
            for devName, devVendor, devModel, devType in sane.get_devices(localOnly=localOnly):
                yield RealSaneDevice(devName, devVendor, devModel, devType)


def scan_frame(dev, f, fileName=None):
    im = None

    #input(f"Press when device is ready to scan frame {f}...")
    print(_("Scanning frame {f}...").format(f=f))
    attempt = 1
    while (attempt <= 10):
        try:
            dev.frame = f
            break
        except:
            time.sleep(2 * attempt)
            attempt += 1

    dev.start()
    try:
        im = dev.snap()
    except Exception as e:
        print(e)
        print(dir(e))
        dev.cancel()
        raise

    if (im is not None) and (fileName is not None):
        print(_("Saving frame {f} as {fileName}.").format(f=f, fileName=fileName))
        im = im.rotate(-90, expand=True)
        im.save(fileName)

def scan(dev, n=4, resolution=2820, exposure=125, fileNamePattern='diapo{:04d}.png'):
    with dev:
        dev.exposure = exposure
        dev.resolution = resolution

        input(_("Insert slide holder and press enter.") + '\n')

        for i in range(0, n):
            m = 0
            while (m <= 9999):
                fileName = fileNamePattern.format(m)
                if not os.path.exists(fileName):
                    break
                m += 1
            else:
                raise OverflowError(_("{} to {} already exist!").format(fileNamePattern.format(0), fileNamePattern.format(9999)))

            scan_frame(dev, i + 1, fileName)

        print(_("Eject slide holder."))
        # To (almost) eject the slide holder
        #dev.resolution = 100
        #for i in range(n - 1, 0, -1):
        #    scan_frame(dev, i)

        # Eject slide holder (FIXME does not work: Impossible to apply frame selection without actually scanning...)
        #input("Press when device is ready...")
        #dev.frame = 0xFF
        #dev.start()
        #try:
        #    input("Press when device is ready...")
        #finally:
        #    dev.cancel()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=_("Scan slides with Minolta DiMAGE Scan Dual II"))
    parser.add_argument('-n', '--number', action='store', type=int, default=4, help=_("Number of slides to scan (default: 4)"))
    parser.add_argument('-r', '--resolution', action='store', type=int, default=2820, help=_("Scan resolution (default: 2820)"))
    parser.add_argument('-e', '--exposure', action='store', type=int, default=125, help=_("Scan exposure (default: 125)"))
    parser.add_argument('-0', '--dry-run', action='store_true', help=_("Do not actually scan, just print the commands that would be executed"))
    args = parser.parse_args()

    # NOTE Scan resolution must be > 200
    if (args.resolution < 200):
        warning(_("Scan resolution is to low ({} < 200)").format(args.resolution))
        args.resolution = 200

    print(_("Number of slides to scan: {}").format(args.number))
    print(_("Scan resolution: {}").format(args.resolution))
    print(_("Scan exposure: {}").format(args.exposure))
    print(_("Dry run: {}").format(args.dry_run))

    with Sane(args.dry_run) as s:
        for dev in s.get_devices(localOnly=True):
            print(_("Found device '{devName}' ({devVendor} {devModel} {devType})").format(devName=dev.name, devVendor=dev.vendor, devModel=dev.model, devType=dev.type))
            if dev.name.startswith('avision') and (dev.type == 'film scanner'):
                scan(dev, n=args.number, resolution=args.resolution, exposure=args.exposure)
                break
        else:
            print(_("No avision film scanner found."))
