"""Prism 63 • Procedural animation in Python and GLSL."""

SCENES = ("fire", "supernova", "blackhole")


def timeline_for(scene="fire"):
    """Return a scene's cue sheet without opening a GPU context."""
    if scene == "fire":
        from . import cues as timeline
    elif scene == "supernova":
        from . import supernova as timeline
    elif scene == "blackhole":
        from . import blackhole as timeline
    else:
        raise ValueError(f"Unknown scene: {scene}")
    return timeline
