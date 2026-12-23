"""Fabrique ../index.html : source.html + le générateur de QR codes (qrcode-generator 1.4.4, licence MIT)."""
from pathlib import Path
d = Path(__file__).parent
js = (d / 'qrcode.js').read_text().replace('</script', '<\\/script')
(d.parent / 'index.html').write_text((d / 'source.html').read_text().replace('/*QR*/', js))
