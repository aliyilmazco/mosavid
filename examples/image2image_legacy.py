import argparse
import glob
import time
from itertools import product
from multiprocessing.dummy import Pool as ThreadPool

import cv2
import numpy as np


def get_args():
    parser = argparse.ArgumentParser("Ali Yilmaz Photomosaic")
    parser.add_argument(
        "--input", type=str, default="data/test-img14.jpeg", help="Path to input image"
    )
    parser.add_argument(
        "--output", type=str, default="data/output.jpg", help="Path to output image"
    )
    parser.add_argument(
        "--pool", type=str, default="colored", help="Path to directory containing component images"
    )
    parser.add_argument("--stride", type=int, default=10, help="Size of each component image")
    args = parser.parse_args()
    return args


def process_image(image_path, size):
    image = cv2.imread(image_path, cv2.IMREAD_COLOR)
    image = cv2.resize(image, (size, size))
    avg_color = cv2.mean(image)[:3]
    return image, np.array(avg_color)


def get_component_images(path, size):
    image_paths = glob.glob(f"{path}/*.png") + glob.glob(f"{path}/*.jpg")
    with ThreadPool() as pool:
        results = pool.starmap(process_image, [(image_path, size) for image_path in image_paths])
    images, avg_colors = zip(*results)
    return list(images), np.array(avg_colors)


def main(opt):
    start_time = time.time()
    input_image = cv2.imread(opt.input, cv2.IMREAD_COLOR)
    height, width, _ = input_image.shape
    blank_image = np.zeros((height, width, 3), np.uint8)
    images, avg_colors = get_component_images(opt.pool, opt.stride)

    for i, j in product(range(int(width / opt.stride)), range(int(height / opt.stride))):
        partial_input_image = input_image[
            j * opt.stride : (j + 1) * opt.stride, i * opt.stride : (i + 1) * opt.stride
        ]
        partial_avg_color = cv2.mean(partial_input_image)[:3]
        distance_matrix = np.linalg.norm(partial_avg_color - avg_colors, axis=1)
        idx = np.argmin(distance_matrix)
        blank_image[
            j * opt.stride : (j + 1) * opt.stride, i * opt.stride : (i + 1) * opt.stride
        ] = images[idx]

    cv2.imwrite(opt.output, blank_image)
    end_time = time.time()
    print(f"Execution Time: {end_time - start_time:.2f} seconds")


if __name__ == "__main__":
    opt = get_args()
    main(opt)
