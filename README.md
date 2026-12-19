# SliceTools

Personal FreeCAD tools. Current commands:

- **Slice body with planes**: select a body plus one or more datum planes
  (or origin planes) and run the command. The body is split along every plane
  and each piece becomes its own PartDesign Body. The original is hidden.
  If only planes are selected, the body that owns them is used.

## Install

Preferences > Addon Manager > Custom repositories, add this repo's URL,
then install SliceTools from the Addon Manager and restart FreeCAD.
