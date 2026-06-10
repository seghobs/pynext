from pynext import div, h1, p, Link, Head, title

def Page():
    return div(
        Head(
            title("Sayfa Bulunamadı - PyNext Özel 404")
        ),
        div(
            h1("Opps! Özel 404 Hata Sayfası"),
            p("Aradığınız sayfa PyNext web çatı yönlendiricisinde bulunamadı."),
            Link("Anasayfaya Geri Dön", href="/", className="btn btn-primary"),
            className="card",
            style="text-align: center; margin-top: 5rem; max-width: 600px; padding: 3rem;"
        ),
        className="container",
        style="display: flex; justify-content: center;"
    )
