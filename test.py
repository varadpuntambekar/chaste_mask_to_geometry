from pandas import *
from numpy import *
from matplotlib.pyplot import *
import skimage
from skimage.filters import *
from skimage.draw import polygon as draw_polygon

import rasterio
from rasterio.plot import show
import numpy as np
import matplotlib.pyplot as plt

import urllib.request
from pathlib import Path

from skimage import morphology
from skan import draw
from skan import Skeleton, summarize
from scipy import sparse

from chaste_mask_to_geometry import mask_to_vertex_mesh
from skimage.color import rgb2gray
from skimage.filters import gaussian, threshold_otsu
from skimage.morphology import white_tophat, disk, remove_small_objects

if __name__ == "__main__":
    filepath = Path("/Users/varad/Desktop/Lenovo Desktop/Oxford/RSE Internship/segment_anything/images/tiff_seq/Blankenship2006Multicellular_SUPMAT.mov000.tif")

# rasterio returns (bands, height, width). This file has 4 bands (RGBA).
    with rasterio.open(filepath) as src:
        chw = src.read()  # (4, H, W)

    print("rasterio shape (C, H, W):", chw.shape)

# Convert to (H, W, C) and drop alpha → RGB uint8 for SAM
    image = np.transpose(chw[:3], (1, 2, 0))
    print("SAM image shape (H, W, C):", image.shape, image.dtype)



    gray = rgb2gray(image)

# Knock down faint cytoplasmic actin / speckle; bright cell-cell junctions remain
    smooth = gaussian(gray, sigma=1.0)

# White tophat = image − opening. Keeps bright structures smaller than the disk
# (junctions) and removes the central glow and cell interiors.
# Disk must be > wall thickness and < a typical cell. disk(100) was too large
# and kept the centre blob.
    network = white_tophat(smooth, footprint=disk(12))

# Slightly above Otsu so dim interior filaments drop out
    binary_image = network > 1.2 * threshold_otsu(network)
    binary_image = remove_small_objects(binary_image, min_size=40)
    
    x1, x2 = 200, 400
    y1, y2 = 200, 350

    second_binary_image = binary_image[y1:y2, x1:x2]


    mask_to_vertex_mesh(second_binary_image, "test_mesh", draw_graph=True)
    print("Vertex mesh created successfully")



