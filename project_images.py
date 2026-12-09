from io import BytesIO
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_UPLOAD = 5 * 1024 * 1024


def normalize_image(raw: bytes, kind: str) -> tuple[str, bytes]:
    if kind not in ('icon', 'banner') or len(raw) > MAX_UPLOAD:
        raise ValueError('Image invalide ou trop volumineuse.')
    try:
        with Image.open(BytesIO(raw)) as image:
            if image.format not in ('PNG', 'JPEG', 'WEBP') or image.width * image.height > 16_000_000:
                raise ValueError('PNG, JPEG ou WebP uniquement ; 16 megapixels maximum.')
            image = ImageOps.exif_transpose(image).convert('RGBA')
            image.thumbnail((512, 512) if kind == 'icon' else (1600, 900), Image.Resampling.LANCZOS)
            output = BytesIO()
            image.save(output, format='WEBP', quality=90, method=4)
            return 'image/webp', output.getvalue()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError) as exc:
        raise ValueError('Image illisible ou non prise en charge.') from exc
