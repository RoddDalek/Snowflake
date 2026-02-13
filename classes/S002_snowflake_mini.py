"""
    S002_snowflake_mini.py
    Author: Rodolfo Canet
    Purpose: Class rebuilt to be able to work with an array/batch version of Snowflake.
"""

from utils.aux_func import calc_rect_polygon, calc_octa_polygon

import numpy as np
import gdstk


class SnowflakeMini:

    def __init__(self, centre=(0, 0), size=2000, buffer_width=10):

        def generate_centre_text(centre, text, text_size):

            text_cell = gdstk.Cell("Chip name")
            position = (centre[0] - len(text) * text_size / 3.6, centre[1] - text_size / 2)
            text = gdstk.text(text, text_size, position)
            for item in text:
                text_cell.add(item)
            bbox = text_cell.bounding_box()

            return text_cell, bbox

        def generate_octo_areas(centre, size, b_width):

            def reorder_areas(areas):
                areas = [areas[3], areas[0], areas[1], areas[2], areas[4], areas[6], areas[7], areas[5]]
                return areas

            # Create the cell, and the basic polygon for the buffer between areas.
            buffer_cell = gdstk.Cell("Buffer")
            base_buffer = gdstk.Polygon(calc_rect_polygon(centre, size, b_width))
            buffer_cell.add(base_buffer)

            # Generate the rotated and replicated references to the first buffer.
            full_buffer = []
            for i in range(0, 4, 1):
                full_buffer.append(gdstk.Reference(buffer_cell, rotation=i * (np.pi / 4)))

            # Creating auxiliary polygons for area and array creation
            ext_octagon = gdstk.Polygon(calc_octa_polygon(centre, 0.975 * size, 0.975 * size))
            int_octagon = gdstk.Polygon(calc_octa_polygon(centre, 0.400 * size, 0.400 * size))

            # Creation of the final polygonal areas
            centre_area = gdstk.boolean(ext_octagon, int_octagon, "not")
            areas = gdstk.boolean(centre_area, full_buffer, "not", layer=2, datatype=0)

            return reorder_areas(areas)