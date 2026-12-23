"""Fabrique ../index.html : source.html + le logo + le générateur de QR codes (qrcode-generator 1.4.4, licence MIT)."""
import base64
from pathlib import Path
d = Path(__file__).parent
js = (d / 'qrcode.js').read_text().replace('</script', '<\\/script')
logo = 'data:image/png;base64,' + base64.b64encode((d / 'logo.png').read_bytes()).decode()
(d.parent / 'index.html').write_text((d / 'source.html').read_text().replace('%LOGO%', logo).replace('/*QR*/', js))
