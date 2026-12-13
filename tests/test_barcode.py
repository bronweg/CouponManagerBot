from PIL import Image

from barcoder.generator import generate_barcode


def test_generate_barcode_returns_png():
    result = generate_barcode("12345678901234567890", 50.0)

    assert result.read(8) == b"\x89PNG\r\n\x1a\n"
    result.seek(0)
    with Image.open(result) as image:
        image.verify()
    result.seek(0)
    with Image.open(result) as image:
        assert image.format == "PNG"
        width, height = image.size
        assert width > 100
        assert height > 50
        image.load()
