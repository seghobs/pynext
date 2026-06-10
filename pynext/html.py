import html as std_html
import os
import re
import threading
import inspect
import hashlib
import json



# Thread-local storage to collect Head elements during render
render_context = threading.local()

def start_render():
    render_context.head_elements = []

def collect_head_elements():
    elements = getattr(render_context, "head_elements", [])
    render_context.head_elements = []
    return elements


class Element:
    """
    Represents an HTML tag element.
    Provides a React-like component structure in pure Python, 
    allowing composition of components and rendering to string.
    """
    def __init__(self, tag: str, *children, **attributes):
        self.tag = tag.lower()
        self.children = self._flatten(children)
        self.attributes = attributes

    def _flatten(self, items):
        """Flattens nested lists/tuples of children recursively."""
        flat = []
        for item in items:
            if isinstance(item, (list, tuple)):
                flat.extend(self._flatten(item))
            else:
                flat.append(item)
        return flat

    def render(self) -> str:
        """Renders the element and its children to an HTML string."""
        if self.tag == "head-portal":
            if not hasattr(render_context, "head_elements"):
                render_context.head_elements = []
            for child in self.children:
                if isinstance(child, Element):
                    child.attributes["data-pynext-head"] = "true"
                    rendered = child.render()
                elif callable(child):
                    res = child()
                    if isinstance(res, Element):
                        res.attributes["data-pynext-head"] = "true"
                        rendered = res.render()
                    else:
                        rendered = str(res) if res is not None else ""
                elif child is None:
                    continue
                else:
                    rendered = str(child)
                if rendered:
                    render_context.head_elements.append(rendered)
            return ""

        attrs = []
        for k, v in self.attributes.items():
            if v is None or v is False:
                continue
            
            # Map React-like properties to standard HTML properties
            if k == "className":
                k = "class"
            elif k == "htmlFor":
                k = "for"
            elif k == "charSet":
                k = "charset"
            elif k == "httpEquiv":
                k = "http-equiv"
            elif k.startswith("on") and len(k) > 2 and k[2].isupper():
                k = k.lower()

            # Replace snake_case underscores with hyphens (e.g. data_id -> data-id)
            k = k.replace("_", "-")

            if v is True:
                attrs.append(k)
            else:
                escaped_val = std_html.escape(str(v), quote=True)
                attrs.append(f'{k}="{escaped_val}"')

        attr_str = " " + " ".join(attrs) if attrs else ""

        # Self-closing HTML tags
        self_closing_tags = {
            "area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"
        }

        if self.tag in self_closing_tags:
            return f"<{self.tag}{attr_str} />"

        rendered_children = []
        for child in self.children:
            if isinstance(child, Element):
                rendered_children.append(child.render())
            elif callable(child):
                res = child()
                if isinstance(res, Element):
                    rendered_children.append(res.render())
                elif res is not None:
                    rendered_children.append(str(res))
            elif child is None:
                continue
            else:
                # Text/numbers are rendered as safe HTML content.
                # Standard raw strings are allowed (enables inserting unescaped HTML if desired)
                rendered_children.append(str(child))

        children_str = "".join(rendered_children)
        return f"<{self.tag}{attr_str}>{children_str}</{self.tag}>"

    def __str__(self):
        return self.render()


def element_factory(tag: str):
    """Factory helper to generate builder functions for specific HTML tags."""
    def factory(*children, **attributes):
        return Element(tag, *children, **attributes)
    return factory


# Export standard HTML builder functions
html_tag = element_factory("html")
html = html_tag
head = element_factory("head")
body = element_factory("body")
meta = element_factory("meta")
link = element_factory("link")
script = element_factory("script")
title = element_factory("title")
style = element_factory("style")

div = element_factory("div")
span = element_factory("span")
h1 = element_factory("h1")
h2 = element_factory("h2")
h3 = element_factory("h3")
h4 = element_factory("h4")
h5 = element_factory("h5")
h6 = element_factory("h6")
p = element_factory("p")
a = element_factory("a")
button = element_factory("button")
input_tag = element_factory("input")
input = input_tag
form = element_factory("form")
label = element_factory("label")
ul = element_factory("ul")
ol = element_factory("ol")
li = element_factory("li")
img = element_factory("img")
select = element_factory("select")
option = element_factory("option")
textarea = element_factory("textarea")
nav = element_factory("nav")
header = element_factory("header")
footer = element_factory("footer")
main = element_factory("main")
section = element_factory("section")
article = element_factory("article")
aside = element_factory("aside")
table = element_factory("table")
thead = element_factory("thead")
tbody = element_factory("tbody")
tr = element_factory("tr")
th = element_factory("th")
td = element_factory("td")
hr = element_factory("hr")
br = element_factory("br")
pre = element_factory("pre")
code = element_factory("code")
svg = element_factory("svg")
path = element_factory("path")

# Text Formatting Elements
strong = element_factory("strong")
em = element_factory("em")
i = element_factory("i")
b = element_factory("b")
u = element_factory("u")
small = element_factory("small")
sub = element_factory("sub")
sup = element_factory("sup")
mark = element_factory("mark")
blockquote = element_factory("blockquote")

# Media & Embed Elements
iframe = element_factory("iframe")
canvas = element_factory("canvas")
audio = element_factory("audio")
video = element_factory("video")
source = element_factory("source")

# Interactive & Layout Elements
details = element_factory("details")
summary = element_factory("summary")
dialog = element_factory("dialog")

# Extra SVG Elements
g = element_factory("g")
rect = element_factory("rect")
circle = element_factory("circle")
line = element_factory("line")
polyline = element_factory("polyline")
polygon = element_factory("polygon")
text = element_factory("text")

# Form Field & Groups Elements
fieldset = element_factory("fieldset")
legend = element_factory("legend")
optgroup = element_factory("optgroup")
datalist = element_factory("datalist")

# Status & Metrics
progress = element_factory("progress")
meter = element_factory("meter")

# Figures & Advanced Semantic Containers
picture = element_factory("picture")
figure = element_factory("figure")
figcaption = element_factory("figcaption")
time = element_factory("time")
address = element_factory("address")
noscript = element_factory("noscript")
abbr = element_factory("abbr")

# Table Formatting
col = element_factory("col")
colgroup = element_factory("colgroup")



def Link(*children, **attributes):
    """
    Next.js-like Link component for client-side SPA transitions.
    Translates to an <a> tag with data-pynext-link="true" attribute.
    """
    attributes["data-pynext-link"] = "true"
    return Element("a", *children, **attributes)

def Head(*children, **attributes):
    """
    Next.js-like Head component for injecting title, meta, link tags.
    """
    return Element("head-portal", *children, **attributes)


class CSSModules:
    """
    CSS Modules helper for PyNext.
    Parses a .module.css file, hashes the class selectors, and
    allows attribute and dictionary lookups of the hashed names.
    """
    def __init__(self, filename: str):
        # Resolve path relative to caller file
        caller_frame = inspect.stack()[1]
        caller_file = caller_frame.filename
        caller_dir = os.path.dirname(os.path.abspath(caller_file))
        self.filepath = os.path.abspath(os.path.join(caller_dir, filename))
        self.filename = os.path.basename(self.filepath)
        self.mapping = {}
        self._parse()

    def _parse(self):
        if not os.path.exists(self.filepath):
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception:
            return

        # Remove comments
        clean_content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        
        # Match class names: any word starting with . followed by valid identifier characters
        class_names = re.findall(r'\.([a-zA-Z_][a-zA-Z0-9_-]*)', clean_content)
        
        file_hash = hashlib.md5(self.filepath.encode('utf-8')).hexdigest()[:8]
        for cn in set(class_names):
            self.mapping[cn] = f"{cn}_{file_hash}"

    def __getattr__(self, name: str) -> str:
        if name.startswith("__") and name.endswith("__"):
            raise AttributeError()
        return self.mapping.get(name, name)

    def __getitem__(self, name: str) -> str:
        return self.mapping.get(name, name)


class StateVar:
    """Represents a client-side reactive variable mapping to Alpine.js expressions."""
    def __init__(self, name: str):
        self.name = name

    def __str__(self) -> str:
        return self.name

    @property
    def bind(self) -> dict:
        return {"x-text": self.name}

    @property
    def model(self) -> dict:
        return {"x-model": self.name}

    def set(self, expr: str) -> str:
        return f"{self.name} = {expr}"


def useState(name: str, initial_value) -> tuple:
    """
    Next.js-like React useState hook for PyNext client-side reactivity.
    Returns a StateVar helper and an x-data dictionary to unpack on the parent element.
    """
    var = StateVar(name)
    val_str = json.dumps(initial_value)
    return var, {"x-data": f"{{ {name}: {val_str} }}"}




