# Monday show recap post builder

Builds the four 1080x1350 carousel slides for the Monday Instagram post (same design as the Dec 7, 2026 post).

Setup once per session (from this folder):
    npm i @fontsource/poppins        # the brand font, embedded into the slides
    pip install playwright pillow --break-system-packages   # if missing; Chromium must be available

Build:
    python3 -I build_slides.py SPEC.json ../.. OUT_DIR

See the docstring in build_slides.py for the SPEC format, and example_spec_2026-12-07.json for the real Dec 7 post.
Finished slides are published under social/<post date>/ on this site so Metricool can pick them up by link.
