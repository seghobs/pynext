import os
import re
import urllib.request
import urllib.parse
import hashlib
from pynext.html import Element

class GoogleFont(Element):
    """
    GoogleFont optimization element for PyNext.
    Downloads the Google Fonts stylesheet and its font files (.woff2) locally,
    saving them under public/fonts/ and serving them directly from the local server
    to eliminate render-blocking roundtrips and improve CLS (Cumulative Layout Shift).
    Falls back to remote Google Fonts URLs gracefully if offline or request fails.
    """
    def __init__(self, family: str, weights=None, display="swap"):
        self.family = family
        self.weights = weights or [400]
        self.display = display
        
        # Build the remote Google Fonts CSS URL
        weights_str = ";".join(str(w) for w in sorted(self.weights))
        family_encoded = urllib.parse.quote(self.family)
        if weights_str:
            self._fallback_url = f"https://fonts.googleapis.com/css2?family={family_encoded}:wght@{weights_str}&display={self.display}"
        else:
            self._fallback_url = f"https://fonts.googleapis.com/css2?family={family_encoded}&display={self.display}"
            
        local_css_url = self._optimize()
        super().__init__("link", rel="stylesheet", href=local_css_url)

    def _optimize(self) -> str:
        # Resolve target paths
        workspace_dir = os.getcwd()
        public_fonts_dir = os.path.join(workspace_dir, "public", "fonts")
        
        # Build clean filenames
        safe_family = re.sub(r'[^a-zA-Z0-9_-]', '_', self.family).lower()
        weights_suffix = "_".join(str(w) for w in sorted(self.weights))
        css_filename = f"{safe_family}_{weights_suffix}.css"
        
        local_css_url = f"/fonts/{css_filename}"
        target_css_path = os.path.join(public_fonts_dir, css_filename)
        
        # If cache hit, return immediately
        if os.path.exists(target_css_path) and os.path.getsize(target_css_path) > 0:
            return local_css_url
            
        try:
            os.makedirs(public_fonts_dir, exist_ok=True)
            
            # Fetch remote Google CSS using modern desktop User-Agent to ensure WOFF2 assets are returned
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            req = urllib.request.Request(self._fallback_url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=10) as response:
                css_content = response.read().decode("utf-8")
                
            # Regex match all woff2 URLs in the stylesheet
            urls = re.findall(r'url\((https://[^\)]+)\)', css_content)
            
            for url in urls:
                parsed_url = urllib.parse.urlparse(url)
                font_filename = os.path.basename(parsed_url.path)
                if not font_filename.endswith(".woff2"):
                    # Fallback file name
                    url_hash = hashlib.md5(url.encode("utf-8")).hexdigest()
                    font_filename = f"{url_hash}.woff2"
                
                local_font_path = os.path.join(public_fonts_dir, font_filename)
                local_font_url = f"/fonts/{font_filename}"
                
                # Download and cache font file
                if not os.path.exists(local_font_path):
                    font_req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(font_req, timeout=10) as font_resp:
                        font_data = font_resp.read()
                    with open(local_font_path, "wb") as f:
                        f.write(font_data)
                
                # Replace remote URL with local route
                css_content = css_content.replace(url, local_font_url)
                
            # Write localized CSS file
            with open(target_css_path, "w", encoding="utf-8") as f:
                f.write(css_content)
                
            print(f"[PyNext Font Optimizer] Localized and cached Google Font: {self.family}")
            return local_css_url
            
        except Exception as e:
            print(f"[PyNext Font Optimizer] Warning: Failed to optimize font '{self.family}', falling back to Google CDN link. Error: {e}")
            return self._fallback_url
