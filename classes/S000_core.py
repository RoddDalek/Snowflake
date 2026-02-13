"""
    S000_core.py
    Author: Rodolfo Canet
    Purpose: Class that holds the core methods to inherit for future classes.
"""

from pathlib import Path

import gdstk


class GDSCore:

    def __init__(self):

        self.centre, self.size, self.buffer_size = None, None, None
        self.cell = None
        self.base_elements = []

    def write_gds(self, debug=0):

        lib = gdstk.Library()
        for item in self.base_elements:
            lib.add(item)
        lib.add(self.cell)

        cwd = Path(__file__).parent.parent
        filename = str(self.cell.name) + ".gds"
        data = cwd / "gds_files" / filename

        lib.write_gds(data)
        if debug:
            print(gdstk.gds_info(data))
