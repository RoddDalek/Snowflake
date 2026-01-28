"""
    snowflake_3.py
    Author: Rodolfo Canet
    Purpose: Function to create a GDS file for the structure of Snowflake III.
"""

from scripts.utils.aux_func import calc_rect_polygon, calc_octa_polygon, calc_arrow_polygon, read_pars_file
from pathlib import Path

import numpy as np
import gdstk
import math

class SnowflakeIII:

    def __init__(self, centre=(0, 0), size=2000, buffer_size=10, file=None):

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

        def construct_area(area, pattern, a, b, phi, shape, radius, chiral=False, inverse=False):

            def get_lattice_vector(pattern="rectangular", a=1, b=1, phi=0):

                a1, a2 = [], []
                if pattern == "oblique":
                    a1 = (a, 0)
                    a2 = (b * math.cos(phi), b * math.sin(phi))
                if pattern == "square":
                    a1 = (a, 0)
                    a2 = (0, a)
                if pattern == "rectangular":
                    a1 = (a, 0)
                    a2 = (0, b)
                if pattern == "hexagonal":
                    a1 = (a, 0)
                    a2 = (a / 2, a * math.sqrt(3) / 2)
                return np.array(a1), np.array(a2)

            def calculate_limits(area, a1, a2):

                bbox = area.bounding_box()
                bbox_dx, bbox_dy = bbox[1][0] - bbox[0][0], bbox[1][1] - bbox[0][1]
                n_x, n_y = int(bbox_dx / a1[0]), int(bbox_dy / a2[1])

                return bbox[0][0], bbox[0][1], n_x, n_y

            def generate_lattice(x0, y0, n_x, n_y, a1, a2):

                points = []
                for i in range(-n_x, n_x, 1):
                    for j in range(0, n_y, 1):
                        x1 = x0 + i * a1[0] + j * a2[0]
                        y1 = y0 + i * a1[1] + j * a2[1]
                        points.append([(x1, y1), 0])
                return points

            def generate_chiral_lattice(x0, y0, n_x, n_y, a1, a2):

                points = []
                for i in range(-n_x, n_x, 1):
                    for j in range(0, n_y, 1):
                        x1 = x0 + i * a1[0] + j * a2[0]
                        y1 = y0 + i * a1[1] + j * a2[1]
                        aux_alpha = math.atan(y1/x1)
                        points.append([(x1, y1), aux_alpha])
                return points

            def populate_area(area, points, shape, radius):

                def generate_element(shape, radius):

                    element = None
                    if shape == "pillar":
                        element = gdstk.ellipse(self.centre, radius=radius, tolerance=0.005, layer=1)
                    if shape == "arrow":
                        element = gdstk.Polygon(calc_arrow_polygon(self.centre, radius, radius / 3))

                    return element

                aux_name = shape + "_" + str(len(self.base_elements))
                aux_element = generate_element(shape, radius)
                aux_cell = gdstk.Cell(aux_name)

                aux_cell.add(aux_element)
                self.base_elements.append(aux_cell)

                array = []
                """
                    This version of the point_check is the slowest, but works 100%.
                    If too slow, change to just one point and allow some to go through.
                """
                for point in points:
                    aux_check = True
                    aux_element = gdstk.Reference(self.base_elements[-1], point[0], rotation=point[1])
                    for aux_point in aux_element.get_polygons()[0].points:
                        if not area.contain_all(aux_point):
                            aux_check = False
                    if aux_check:
                        array.append(aux_element)

                return array

            def generate_param_text(area, shape, a, b, phi, inverse):
                pass

            a1, a2 = get_lattice_vector(pattern, a, b, phi)
            x0, y0, n_x, n_y = calculate_limits(area, a1, a2)
            if chiral:
                points = generate_chiral_lattice(x0, y0, n_x, n_y, a1, a2)
            else:
                points = generate_lattice(x0, y0, n_x, n_y, a1, a2)
            array = populate_area(area, points, shape, radius)
            if inverse:
                array = [gdstk.boolean(area, element, operation='not') for element in array]

            return array

        def write_gds():

            lib = gdstk.Library()
            for item in self.base_elements:
                lib.add(item)
            lib.add(self.cell)

            cwd = Path(__file__).parent.parent
            data = cwd / "gds_files" / "snowflake_III.gds"

            lib.write_gds(data)
            # print(gdstk.gds_info(data))

        # Designate basic properties
        self.centre, self.size, self.buffer_size = centre, size, buffer_size
        self.cell = gdstk.Cell("Snowflake III")
        self.base_elements = []

        # Generates and add centre text
        text_cell, aux_bbox = generate_centre_text(self.centre, f"Snowflake III", 50)
        text_position = (self.centre[0] - (aux_bbox[0][0] + aux_bbox[1][0]) / 2,
                         self.centre[1] - (aux_bbox[0][1] + aux_bbox[1][1]) / 2)
        self.cell.add(gdstk.Reference(text_cell, text_position))

        # Generate the areas of the chip
        areas = generate_octo_areas(self.centre, self.size, self.buffer_size)
        for area in areas:
            self.cell.add(area)

        # Select parameters for the areas or read file with the parameters
        if file:
            aux_areas = []
            pars = read_pars_file(file)
            for i in range(0, len(pars)):
                aux_areas.append(construct_area(areas[i], pars[i][0], float(pars[i][1]), float(pars[i][2]),
                                                float(pars[i][3]), pars[i][4], float(pars[i][5]), chiral=pars[i][6]))
            areas = aux_areas
        else:
            areas = [construct_area(areas[0], "hexagonal", 1.008, 1, 0, "arrow", 0.395, chiral=True),
                     construct_area(areas[1], "hexagonal", 1.008, 1, 0, "arrow", 0.395, chiral=True),
                     construct_area(areas[2], "hexagonal", 1.008, 1, 0, "arrow", 0.395, chiral=True),
                     construct_area(areas[3], "hexagonal", 1.008, 1, 0, "arrow", 0.395, chiral=True),
                     construct_area(areas[4], "hexagonal", 1.008, 1, 0, "arrow", 0.395, chiral=True),
                     construct_area(areas[5], "hexagonal", 1.008, 1, 0, "arrow", 0.395, chiral=True),
                     construct_area(areas[6], "hexagonal", 1.008, 1, 0, "arrow", 0.395, chiral=True),
                     construct_area(areas[7], "hexagonal", 1.024, 1, 0, "arrow", 0.395, chiral=True)]

        # Add elements to the cell.
        for area in areas:
            for element in area:
                try:
                    self.cell.add(element)
                except TypeError:
                    self.cell.add(element[0])
        self.base_elements.append(text_cell)

        write_gds()


if __name__ == '__main__':
    snowflake_III = SnowflakeIII(file=r"C:\Users\canetr1\OneDrive - Aalto University\PycharmProjects\Snowflake\gds_files\pars_file.txt")