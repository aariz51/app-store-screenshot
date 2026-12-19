"""Style registry. Each style is an independent design language with its own layouts."""
from . import bold_blue, brand_flow, dark_neon, feature_led, minimal_editorial, pickle_cream, warm_premium

STYLES = {mod.NAME: mod for mod in (warm_premium, bold_blue, feature_led, dark_neon, minimal_editorial, pickle_cream, brand_flow)}
