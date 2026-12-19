# SPDX-License-Identifier: LGPL-2.1-or-later
"""Core slicing logic. No GUI imports, so it can be tested headless."""

import FreeCAD as App
import Part

MIN_VOLUME = 1e-9  # mm^3; smaller pieces are discarded as slivers


def is_plane(obj):
    """True for datum planes (PartDesign::Plane) and origin planes (App::Plane)."""
    return obj.TypeId in ("PartDesign::Plane", "App::Plane", "Part::Datum") and (
        obj.TypeId != "Part::Datum" or obj.TypeId.endswith("Plane")
    )


def is_sliceable(obj):
    """True for anything with a solid shape that is not a plane."""
    if is_plane(obj) or not hasattr(obj, "Shape"):
        return False
    shape = obj.Shape
    return (not shape.isNull()) and len(shape.Solids) > 0


def resolve_selection(objects):
    """Work out (source, planes) from a list of selected objects.

    If only planes are selected, the Body that owns them is used.
    Raises ValueError with a user-readable message when it cannot decide.
    """
    planes, sources = [], []
    for obj in objects:
        if is_plane(obj):
            if obj not in planes:
                planes.append(obj)
        elif is_sliceable(obj):
            if obj not in sources:
                sources.append(obj)

    if not planes:
        raise ValueError("Select at least one datum plane (and the body to slice).")

    if not sources:
        owners = []
        for p in planes:
            owner = p.getParentGeoFeatureGroup()
            if owner is not None and owner not in owners:
                owners.append(owner)
        owners = [o for o in owners if is_sliceable(o)]
        if len(owners) == 1:
            sources = owners
        else:
            raise ValueError("Select the body you want to slice along with the planes.")

    if len(sources) > 1:
        raise ValueError("Select only one body to slice (found %d)." % len(sources))

    return sources[0], planes


def plane_frame(obj):
    """Return (point, normal) of a plane in global coordinates."""
    pl = obj.getGlobalPlacement()
    return pl.Base, pl.Rotation.multVec(App.Vector(0, 0, 1))


def _half_space_box(point, normal, size):
    """A big box filling the half space on the +normal side of the plane."""
    box = Part.makeBox(size, size, size, App.Vector(-size / 2, -size / 2, 0))
    box.Placement = App.Placement(point, App.Rotation(App.Vector(0, 0, 1), normal))
    return box


def slice_shape(shape, frames):
    """Split `shape` with every plane. Returns a list of Solids.

    `frames` is a list of (point, normal) tuples in global coordinates.
    Every plane splits each piece it passes through.
    """
    bb = shape.BoundBox
    pieces = list(shape.Solids)

    for point, normal in frames:
        dist = (bb.Center - point).Length
        size = 2.0 * (bb.DiagonalLength + dist) + 1.0
        box = _half_space_box(point, normal, size)

        new_pieces = []
        for solid in pieces:
            # Skip the booleans when the plane does not touch this piece.
            sbb = solid.BoundBox
            d = normal.dot(sbb.Center - point)
            reach = sbb.DiagonalLength / 2.0
            if abs(d) > reach + 1e-7:
                new_pieces.append(solid)
                continue

            for part in (solid.common(box), solid.cut(box)):
                for s in part.Solids:
                    if s.Volume > MIN_VOLUME:
                        new_pieces.append(s)
        pieces = new_pieces

    return pieces


def slice_to_bodies(doc, source, plane_objs):
    """Slice `source` with the planes and create one Body per piece.

    The original is hidden, not deleted. Returns the new Body objects.
    """
    pieces = slice_shape(source.Shape, [plane_frame(p) for p in plane_objs])

    if len(pieces) < 2:
        raise RuntimeError(
            "The selected planes do not cut through the object, "
            "so no new pieces were produced."
        )

    bodies = []
    for i, solid in enumerate(pieces, start=1):
        label = "%s_slice%d" % (source.Label, i)

        base = doc.addObject("Part::Feature", "%s_slice%d_base" % (source.Name, i))
        base.Label = label + "_base"
        base.Shape = solid

        body = doc.addObject("PartDesign::Body", "%s_slice%d" % (source.Name, i))
        body.Label = label
        body.BaseFeature = base
        bodies.append(body)

        if getattr(base, "ViewObject", None):
            base.ViewObject.Visibility = False

    if getattr(source, "ViewObject", None):
        source.ViewObject.Visibility = False

    doc.recompute()
    return bodies
