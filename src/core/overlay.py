"""
pyMeow overlay drawing.
All offsets are computed from `fov` so the overlay is correct at any FOV value.
"""

import pyMeow as pm


def draw(xloc, yloc, fov: int,
         show_fov: bool, show_outlines: bool,
         show_overlay: bool, show_text: bool,
         cx: int, cy: int,
         is_valid: bool):
    """Draw one overlay frame.  Call inside the pyMeow overlay loop."""
    pm.begin_drawing()

    # FOV circle
    if show_fov:
        pm.draw_circle_lines(cx, cy, fov, pm.get_color("white"))

    # Watermark
    if show_text:
        pm.draw_text("DivertiAimbot V2.0", 10, 10, 15, pm.get_color("white"))

    if is_valid and xloc:
        ox = cx - fov    # screen-space origin of the FOV box
        oy = cy - fov

        if show_overlay:
            bw = max(xloc) - min(xloc)
            bh = max(yloc) - min(yloc)
            pm.draw_rectangle_lines(
                min(xloc) + ox, min(yloc) + oy,
                bw, bh,
                pm.get_color("lime"), lineThick=2.0,
            )

        if show_text:
            pm.draw_text(
                "Enemy detected!",
                min(xloc) + ox,
                min(yloc) + oy - 20,
                15,
                pm.get_color("yellow"),
            )

        if show_outlines:
            for i in range(len(xloc)):
                pm.draw_pixel(xloc[i] + ox, yloc[i] + oy, pm.get_color("white"))

    pm.end_drawing()
