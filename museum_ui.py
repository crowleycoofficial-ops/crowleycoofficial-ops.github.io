"""MUSEUM: presentation helpers for documented non-martial art and books."""
from html import escape

ART_CATEGORIES={"jewellery","sculpture","painting","engraving","numismatics"}
def enabled(category):
    return category in ART_CATEGORIES

def mount(l,markup,src,kind="photo"):
    """Keep the original image attributes; direct link works without JavaScript."""
    assert kind in ("photo","book")
    label=("Agrandir la couverture" if kind=="book" else "Agrandir la photographie") if l=="fr" else ("Enlarge cover" if kind=="book" else "Enlarge photograph")
    return f'<a class="museum-image-link" data-museum-image href="{escape(src,quote=True)}" aria-label="{label}">{markup}<span class="museum-enlarge" aria-hidden="true">{label} ↗</span></a>'

def selftest():
    src="../assets/example.webp"
    img='<img src="../assets/example.webp" alt="Example" width="100" height="200">'
    result=mount("en",img,src)
    assert img in result and 'href="../assets/example.webp"' in result
    assert "Enlarge photograph" in result
    assert enabled("painting") and not enabled("whipmaking")
    print("PASS: MUSEUM original image markup and direct image fallback.")
