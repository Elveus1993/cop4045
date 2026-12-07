"""Problem 4: miniature (tilt-shift) effect using img_blur.

Blurs horizontal bands of an image with n x n averaging filters at
different sizes so the top and bottom are strongly blurred while the
middle stays sharp, producing the classic "miniature" look.
"""
import numpy as np

from image_blur import image_load, image_save, img_blur


def _odd(n):
    """Return the nearest odd positive integer to n.

    img_blur's neighbourhood offsets use int(n / 2), so an even side
    length produces an off-centre window. Forcing odd sides keeps the
    filter centred.

    Args:
        n: Any integer.

    Returns:
        An odd int >= 1.
    """
    n = max(1, int(n))
    return n if n % 2 == 1 else n + 1


def _blur_sizes(n_slices, max_ksize):
    """Return one odd matrix side length per slice.

    The central slice(s) get size 1 (no blur); sizes grow linearly
    toward the top and bottom, capped at max_ksize.

    Args:
        n_slices: Number of slices (>= 3).
        max_ksize: Matrix side length for the outermost slices.

    Returns:
        List of n_slices odd ints in [1, max_ksize].
    """
    centre = (n_slices - 1) / 2.0
    if centre == 0:
        return [_odd(max_ksize)]
    sizes = []
    for i in range(n_slices):
        d = abs(i - centre) / centre       # 0 at centre, 1 at edges
        sizes.append(_odd(round(max_ksize * d)))
    return sizes


def _uniform_weights(ksize):
    """Return a ksize x ksize matrix of ones (box filter).

    img_blur divides by the matrix sum, so ones() gives a uniform
    averaging filter. For a smoother fall-off use the handout's
    make_samples_weightcenter to build a weighted matrix instead.

    Args:
        ksize: Matrix side length (odd, >= 1).

    Returns:
        float64 ndarray of shape (ksize, ksize).
    """
    return np.ones((ksize, ksize), dtype=np.float64)


def img_miniature(img, n_slices=5, max_ksize=31):
    """Apply the miniature effect with per-slice blur strengths.

    The full image is blurred once per distinct matrix size, then the
    rows that belong to each slice are copied into a fresh output
    array. Blurring the whole image (instead of per-slice crops)
    avoids artificial dark borders at slice boundaries: img_blur
    darkens pixels whose neighbourhood falls outside the image, and
    cropping would create such a border at every slice edge. A slight
    darkening of the true image border remains and is expected.

    Args:
        img: Color image (h, w, c) of dtype uint8 (e.g. a JPEG).
        n_slices: Number of horizontal slices; must be >= 3.
        max_ksize: Blur matrix side length at the top and bottom
            (odd, 3 <= max_ksize <= 31 per the handout).

    Returns:
        New uint8 array of the same shape as img.

    Raises:
        ValueError: If n_slices < 3, max_ksize < 3, img is not 3D,
            or img is not uint8.
    """
    if n_slices < 3:
        raise ValueError("n_slices must be >= 3")
    if max_ksize < 3:
        raise ValueError("max_ksize must be >= 3")
    if img.ndim != 3:
        raise ValueError(
            "img must be a color (h, w, c) array, not grayscale"
        )
    if img.dtype != np.uint8:
        raise ValueError(
            f"img must be uint8 (JPEG); got {img.dtype}. "
            "img_blur casts to uint8, so float inputs truncate to 0."
        )

    h = img.shape[0]
    # Integer boundaries guarantee bounds[-1] == h and full coverage
    # even when h is not divisible by n_slices.
    bounds = [(i * h) // n_slices for i in range(n_slices + 1)]
    sizes = _blur_sizes(n_slices, max_ksize)

    # Blur the whole image once per distinct size; 1 means no blur.
    blurred = {}
    for ksize in set(sizes):
        if ksize <= 1:
            continue
        blurred[ksize] = img_blur(img, _uniform_weights(ksize))

    out = img.copy()
    for i, ksize in enumerate(sizes):
        if ksize <= 1:
            continue
        top, bot = bounds[i], bounds[i + 1]
        out[top:bot] = blurred[ksize][top:bot]

    assert out.shape == img.shape
    assert out.dtype == img.dtype
    return out


def main():
    """Load a photo, apply the miniature effect, save the result."""
    # Use a color JPEG of about 800x480 for reasonable runtime.
    src = "my_photo.jpg"
    # Build the output name here; the handout's fmt_save_filename is
    # fragile with dotted or absolute paths.
    dst = "my_photo_miniature.png"

    try:
        img = image_load(src)
    except OSError as exc:
        print(f"Could not load {src!r}: {exc}")
        raise

    out = img_miniature(img, n_slices=5, max_ksize=31)
    print("Input  shape/dtype:", img.shape, img.dtype)
    print("Output shape/dtype:", out.shape, out.dtype)

    try:
        image_save(dst, out)
    except OSError as exc:
        print(f"Could not save {dst!r}: {exc}")
        raise
    print(f"Saved miniature to {dst}")


if __name__ == "__main__":
    main()