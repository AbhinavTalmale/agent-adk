"""
Resource templates — 3 preset configurations for Docker deployments.
Think of these like T-shirt sizes for infrastructure.
"""

# Dict of template_name -> config
# These values get passed as env vars to docker-compose
TEMPLATES = {
    "small": {
        "label": "Small",
        "description": "Lightweight — dev/testing, minimal resources.",
        "cpu_limit": "0.25",      # Quarter CPU core
        "memory_limit": "128M",   # 128 MB RAM
        "replicas": 1,
    },
    "medium": {
        "label": "Medium",
        "description": "Balanced — moderate traffic, good default.",
        "cpu_limit": "0.5",       # Half CPU core
        "memory_limit": "256M",   # 256 MB RAM
        "replicas": 1,
    },
    "large": {
        "label": "Large",
        "description": "High capacity — production-like loads.",
        "cpu_limit": "1.0",       # Full CPU core
        "memory_limit": "512M",   # 512 MB RAM
        "replicas": 2,            # Two containers
    },
}
