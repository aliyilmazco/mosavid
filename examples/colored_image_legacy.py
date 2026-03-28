import os

import cv2
import numpy as np
from sklearn.cluster import KMeans


# TODO: Merge with main code.
def reduce_colors_kmeans(image, n_colors=100):
    pixels = image.reshape(-1, 3)

    kmeans = KMeans(n_clusters=n_colors, random_state=42)
    kmeans.fit(pixels)
    reduced_colors = kmeans.cluster_centers_.astype(int)

    return reduced_colors


def apply_tones(image_path, reduced_colors, output_dir):
    image = cv2.imread(image_path)

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for i, (r, g, b) in enumerate(reduced_colors):
        tone_image = np.full_like(image, (b, g, r))
        combined_image = cv2.addWeighted(image, 0.5, tone_image, 0.5, 0)
        output_path = os.path.join(output_dir, f"tone_{i + 1}.jpg")
        cv2.imwrite(output_path, combined_image)


image_path = "data/input.jpg"
output_dir = "colored"

# Resmi yükle
image = cv2.imread(image_path)

reduced_colors = reduce_colors_kmeans(image, n_colors=100)

apply_tones(image_path, reduced_colors, output_dir)
