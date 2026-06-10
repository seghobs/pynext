from pynext import div, h1, p, CSSModules, Head, title

styles = CSSModules("css_test.module.css")

def Page():
    return div(
        Head(
            title("CSS Modules Test - PyNext")
        ),
        div(
            h1("CSS Modules Works!", className=styles.title),
            p("This card uses CSS Modules class name hashing to ensure there are no collisions with other styles in the project.", className=styles.text),
            className=styles.card
        ),
        style="padding: 20px; text-align: center;"
    )
