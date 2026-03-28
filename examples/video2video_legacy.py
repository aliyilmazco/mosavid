import argparse
import glob
from itertools import product

import cv2
import numpy as np


# TODO: speed update
def get_args():
    parser = argparse.ArgumentParser("Viet Nguyen Photomosaic")
    parser.add_argument(
        "--input",
        type=str,
        default="/Users/aliyilmaz/Downloads/11900280_1080_1920_30fps.mp4",
        help="Path to input video",
    )
    parser.add_argument(
        "--output", type=str, default="data/output.mp4", help="Path to output video"
    )
    parser.add_argument(
        "--pool", type=str, default="face", help="Path to directory containing component images"
    )
    parser.add_argument("--stride", type=int, default=10, help="Size of each component image")
    parser.add_argument("--fps", type=int, default=0, help="Frame per second")
    parser.add_argument("--overlay_ratio", type=float, default=0.2, help="Overlay width ratio")
    args = parser.parse_args()
    return args


def get_component_images(path, size):
    images = []
    avg_colors = []
    for image_path in glob.glob(f"{path}/*.png") + glob.glob(f"{path}/*.jpg"):
        image = cv2.imread(image_path, cv2.IMREAD_COLOR)
        if image is not None:
            image = cv2.resize(image, (size, size))
            images.append(image)
            avg_color = np.mean(image, axis=(0, 1))
            avg_colors.append(avg_color)
    if len(avg_colors) == 0:
        raise ValueError("No images found or all images are invalid.")
    return images, np.array(avg_colors)


def main(opt):
    cap = cv2.VideoCapture(opt.input)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS)) if opt.fps == 0 else opt.fps
    out = cv2.VideoWriter(opt.output, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    images, avg_colors = get_component_images(opt.pool, opt.stride)

    while cap.isOpened():
        flag, frame = cap.read()
        if not flag:
            break

        blank_image = np.zeros((height, width, 3), np.uint8)
        stride = opt.stride

        # Bölgesel renk ortalamalarını hesapla
        for i, j in product(range(0, width, stride), range(0, height, stride)):
            partial_input_image = frame[j : j + stride, i : i + stride]
            if partial_input_image.shape[0] == stride and partial_input_image.shape[1] == stride:
                partial_avg_color = np.mean(partial_input_image, axis=(0, 1))
                distance_matrix = np.linalg.norm(avg_colors - partial_avg_color, axis=1)
                idx = np.argmin(distance_matrix)
                blank_image[j : j + stride, i : i + stride] = images[idx]

        if opt.overlay_ratio:
            overlay_size = (int(width * opt.overlay_ratio), int(height * opt.overlay_ratio))
            overlay = cv2.resize(frame, overlay_size)
            blank_image[height - overlay_size[1] :, width - overlay_size[0] :] = overlay

        out.write(blank_image)

    cap.release()
    out.release()


if __name__ == "__main__":
    opt = get_args()
    main(opt)
