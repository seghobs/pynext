from pynext import div, h1, p, Link, Head, title, pre

def Page(error=None):
    return div(
        Head(
            title("Sunucu Hatası - PyNext Özel 500")
        ),
        div(
            h1("Opps! Özel 500 Sunucu Hatası"),
            p("Sunucu tarafında bir işlem yürütülürken hata oluştu."),
            pre(str(error) if error else "Bilinmeyen Sunucu Hatası", style="background: rgba(239, 68, 68, 0.05); color: #f87171; padding: 1rem; border-radius: 8px; border: 1px solid rgba(239, 68, 68, 0.1); font-family: monospace;"),
            Link("Anasayfaya Geri Dön", href="/", className="btn btn-secondary"),
            className="card",
            style="margin-top: 5rem; padding: 3rem;"
        ),
        className="container",
        style="display: flex; justify-content: center;"
    )
