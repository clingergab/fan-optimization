"""The first set of one-piece shapes: names, mode amplitudes in millimetres, and what each one probes.

Mode names are explained in one_piece.py and in the README. +z is the face that leads on the up stroke
(read_run.py: the down stroke moves the tip towards -z).
"""

SHAPES = {
    "flat": {
        "params": {},
        "what": "The baseline: a flat one-piece fan.",
    },
    "curl_up25": {
        "params": {"r2_s0": 25.0},
        "what": "The whole fan curls towards +z, 25 mm at the tip, bending evenly along its length.",
    },
    "curl_down25": {
        "params": {"r2_s0": -25.0},
        "what": "The mirror image of curl_up25. With an even stroke it must give the same numbers with the"
        " two strokes swapped: a check on the solver, not a new shape.",
    },
    "tip_hook30": {
        "params": {"r3_s0": 30.0},
        "what": "The curl is kept to the outer part: 30 mm at the tip, under 4 mm at mid-length.",
    },
    "cup25": {
        "params": {"r1_s2": 25.0},
        "what": "A trough across the spread: the two side edges rise 25 mm at the tip, the centre line stays"
        " in plane.",
    },
    "twist25": {
        "params": {"r1_s1": 25.0},
        "what": "A twist like a propeller's: one side edge 25 mm up at the tip, the other 25 mm down.",
    },
    "pleats4": {
        "params": {"pleat_mm": 4.0, "pleat_count": 12.0},
        "what": "Twelve pleats like a paper fan's: ridges 4 mm above and valleys 4 mm below at the tip,"
        " fading to nothing at the grip.",
    },
    "slats_right": {
        "params": {"pleat_mm": 2.5, "pleat_count": 12.0, "pleat_skew": 1.0},
        "what": "Twelve leaning pleats, a stiff stand-in for ribs turned about their length with cloth"
        " between them: about 6 mm from ridge to valley at the tip, steep on one side.",
    },
    "slats_left": {
        "params": {"pleat_mm": 2.5, "pleat_count": 12.0, "pleat_skew": -1.0},
        "what": "The mirror image of slats_right.",
    },
    "belly15": {
        "params": {"w1_s0": 15.0},
        "what": "A belly: the middle of the fan's length bulges 15 mm towards +z; grip and tip stay in"
        " plane.",
    },
    "scoop": {
        "params": {"r2_s0": 15.0, "r2_s2": 15.0},
        "what": "Mixed: curl and cup the same way, like a shallow spoon. Tip 15 mm up on the centre line,"
        " 30 mm up at the corners.",
    },
    "saddle_pleated": {
        "params": {
            "r2_s0": 20.0,
            "r2_s2": -30.0,
            "w2_s0": 5.0,
            "pleat_mm": 3.0,
            "pleat_count": 12.0,
        },
        "what": "Mixed: a saddle (centre line 20 mm up at the tip, corners 10 mm down), an S-shaped ripple"
        " of 5 mm along the length, and 3 mm pleats.",
    },
}
