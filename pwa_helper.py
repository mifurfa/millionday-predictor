import streamlit.components.v1 as components
import base64
import os

def inject_pwa():
    """Inject PWA meta tags and setup for Streamlit Cloud"""
    
    # Read icon files if they exist
    icon_192_path = os.path.join(os.path.dirname(__file__), 'static', 'icon-192.png')
    icon_512_path = os.path.join(os.path.dirname(__file__), 'static', 'icon-512.png')
    
    # Convert icons to base64 if available
    icon_192_b64 = ""
    icon_512_b64 = ""
    
    try:
        if os.path.exists(icon_192_path):
            with open(icon_192_path, 'rb') as f:
                icon_192_b64 = base64.b64encode(f.read()).decode()
        if os.path.exists(icon_512_path):
            with open(icon_512_path, 'rb') as f:
                icon_512_b64 = base64.b64encode(f.read()).decode()
    except:
        pass
    
    # Create manifest as inline JSON with base64 icons
    manifest = {
        "name": "Million Day AI Predictor",
        "short_name": "Million Day AI",
        "description": "Analisi statistica avanzata e previsioni automatiche per Million Day",
        "start_url": "./",
        "display": "standalone",
        "background_color": "#0E1117",
        "theme_color": "#FF4B4B",
        "orientation": "portrait-primary",
        "icons": []
    }
    
    if icon_192_b64:
        manifest["icons"].append({
            "src": f"data:image/png;base64,{icon_192_b64}",
            "sizes": "192x192",
            "type": "image/png",
            "purpose": "any maskable"
        })
    
    if icon_512_b64:
        manifest["icons"].append({
            "src": f"data:image/png;base64,{icon_512_b64}",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "any maskable"
        })
    
    import json
    manifest_json = json.dumps(manifest)
    manifest_b64 = base64.b64encode(manifest_json.encode()).decode()
    
    # HTML to inject PWA capabilities
    # NOTE: This works on Streamlit Cloud but has limitations on localhost
    html_code = f"""
    <div style="display:none">
        <link rel="manifest" href="data:application/json;base64,{manifest_b64}">
        <meta name="theme-color" content="#FF4B4B">
        <meta name="mobile-web-app-capable" content="yes">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
        <meta name="apple-mobile-web-app-title" content="Million Day AI">
    </div>
    """
    
    # Note: Service Workers require proper HTTPS and static file serving,
    # which works automatically on Streamlit Cloud
    
    components.html(html_code, height=0)
