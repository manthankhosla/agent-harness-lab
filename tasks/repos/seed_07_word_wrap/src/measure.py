"""Line length measurement helper."""


def fits_with_word(current_len: int, word_len: int, max_width: int) -> bool:
    if current_len == 0:
        return word_len <= max_width
    return current_len + word_len <= max_width
