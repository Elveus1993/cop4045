"""Color-to-grayscale animation with NumPy and Matplotlib.

Fades a single color image to its grayscale version and back, forever,
using a generator of pre-computed blended frames.
"""

import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np


def image_load(filename):
    """Load an image file into an ndarray.

    Args:
        filename: Path to an image readable by Matplotlib.

    Returns:
        The image as an ndarray, usually (h, w, 3) or (h, w, 4).
    """
    return plt.imread(filename)


def convert_bw(img):
    """Return a 3-channel grayscale version of an RGB image.

    Averaging is done in float (np.mean promotes uint8 to float64),
    so the per-pixel sum does not wrap around at 255 the way a plain
    uint8 add would. The (h, w) result is broadcast back to (h, w, 3)
    with np.repeat so the output shape matches the input shape.

    Args:
        img: ndarray of shape (h, w, 3) and dtype uint8.

    Returns:
        ndarray of shape (h, w, 3) and dtype uint8 whose three
        channels all equal the per-pixel mean of the input channels.
        The uint8 cast truncates toward zero (not rounds), which is
        acceptable here: the maximum error is 1 and the animation is
        a visual fade, not a numeric result.
    """
    gray = img.mean(axis=2)                              # (h, w), float
    rgb = np.repeat(gray[..., np.newaxis], 3, axis=2)    # (h, w, 3)
    return rgb.astype(np.uint8)


def image_gen(filename, steps=30):
    """Yield frames that fade color -> B/W -> color, forever.

    Each half of the transition uses ``steps`` frames, so one full
    cycle is ``2 * steps`` frames. The blend
    ``img1 * (1 - s) + img2 * s`` promotes to float64 internally
    (uint8 * float), and the final np.uint8(...) truncates each
    channel back to a byte, so no intermediate wrapping occurs.

    Args:
        filename: Path to the color image file to animate.
        steps: Number of frames per half of the transition.

    Yields:
        ndarray frames of dtype uint8, each one blend step between
        the color image and its grayscale version.
    """
    img1 = image_load(filename)                # color
    img2 = convert_bw(img1)                    # grayscale, same shape

    # s goes 0 -> 1 -> 0: color -> B/W -> color.
    svalues = np.hstack([
        np.linspace(0.0, 1.0, steps),
        np.linspace(1.0, 0.0, steps),
    ])

    images = [np.uint8(img1 * (1.0 - s) + img2 * s) for s in svalues]

    while True:                                # loop forever
        for img in images:
            yield img


def main():
    """Build the figure, animation and event loop, then show it."""
    filename = "florida-keys-800-480.jpg"

    fig = plt.figure()
    im = plt.imshow(image_load(filename),
                    interpolation="none", animated=True)
    imggen = image_gen(filename, steps=30)

    def updatefig(*args):
        """Advance the animation by one frame and redraw it.

        Closure over `imggen` and `im` from the enclosing `main`
        scope. No global needed: this function only reads them.

        Args:
            *args: Unused; FuncAnimation passes frame number and
                blit state, which we ignore because the generator
                owns the frame sequence.

        Returns:
            A 1-tuple containing the updated image artist, as
            required by FuncAnimation's blit protocol.
        """
        img_array = next(imggen)
        im.set_array(img_array)
        return (im,)

    ani = animation.FuncAnimation(
        fig, updatefig, interval=60, blit=False,
    )
    plt.title("Color -> grayscale -> color")
    plt.show()


if __name__ == "__main__":
    main()