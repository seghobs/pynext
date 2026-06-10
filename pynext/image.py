import os
import hashlib
from pynext.html import Element

try:
    from PIL import Image as PILImage
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False

def Image(src: str, width=None, height=None, alt="", **attributes) -> Element:
    """
    Next.js-like Image component.
    If Pillow is installed, resizes/optimizes the local source image to WebP and caches it.
    If Pillow is not installed, falls back to standard <img> rendering.
    """
    # Map React-like property names to standard ones
    if "className" in attributes:
        attributes["class"] = attributes.pop("className")

    # If src is external (starts with http/https) or Pillow is not available, return standard img
    if src.startswith(("http://", "https://", "data:")) or not PILLOW_AVAILABLE:
        if width:
            attributes["width"] = width
        if height:
            attributes["height"] = height
        return Element("img", src=src, alt=alt, **attributes)

    # Local image path resolution
    workspace_dir = os.getcwd()
    public_dir = os.path.join(workspace_dir, "public")
    
    clean_src = src.lstrip("/")
    source_path = os.path.join(public_dir, clean_src)
    
    if not os.path.exists(source_path):
        source_path = os.path.join(workspace_dir, clean_src)

    if not os.path.exists(source_path) or not os.path.isfile(source_path):
        print(f"[PyNext Image] Warning: Source image not found: {src}")
        if width:
            attributes["width"] = width
        if height:
            attributes["height"] = height
        return Element("img", src=src, alt=alt, **attributes)

    try:
        # Generate unique hash based on dimensions and modified time
        mtime = os.path.getmtime(source_path)
        h = hashlib.md5(f"{src}_{width}_{height}_{mtime}".encode("utf-8")).hexdigest()[:8]
        
        base_name = os.path.splitext(os.path.basename(source_path))[0]
        optimized_filename = f"{base_name}_{h}.webp"
        
        optimized_dir_rel = "optimized"
        optimized_dir = os.path.join(public_dir, optimized_dir_rel)
        os.makedirs(optimized_dir, exist_ok=True)
        
        optimized_path = os.path.join(optimized_dir, optimized_filename)
        optimized_url = f"/{optimized_dir_rel}/{optimized_filename}"
        
        if not os.path.exists(optimized_path):
            with PILImage.open(source_path) as img:
                w_orig, h_orig = img.size
                
                w_target = int(width) if width else w_orig
                h_target = int(height) if height else h_orig
                
                if width and not height:
                    h_target = int((w_target / w_orig) * h_orig)
                elif height and not width:
                    w_target = int((h_target / h_orig) * w_orig)
                
                if (w_target, h_target) != (w_orig, h_orig):
                    img = img.resize((w_target, h_target), PILImage.Resampling.LANCZOS)
                
                img.save(optimized_path, "WEBP", quality=80)
                print(f"[PyNext Image] Optimized: {src} -> {optimized_url} ({w_target}x{h_target})")

        attributes["src"] = optimized_url
        if width:
            attributes["width"] = width
        if height:
            attributes["height"] = height
        return Element("img", alt=alt, **attributes)

    except Exception as e:
        print(f"[PyNext Image] Error optimizing image {src}: {e}")
        if width:
            attributes["width"] = width
        if height:
            attributes["height"] = height
        return Element("img", src=src, alt=alt, **attributes)
