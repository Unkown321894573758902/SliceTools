# SPDX-License-Identifier: LGPL-2.1-or-later
"""GUI commands for the SliceTools addon."""

import os

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtWidgets

import slicetools_core as core

ICON_DIR = os.path.join(os.path.dirname(__file__), "Resources", "icons")


def _error(message):
    App.Console.PrintError("SliceTools: %s\n" % message)
    QtWidgets.QMessageBox.warning(Gui.getMainWindow(), "Slice Tools", message)


class SliceBodyCommand:
    """Slice a body with the selected datum planes into separate Bodies."""

    def GetResources(self):
        return {
            "Pixmap": os.path.join(ICON_DIR, "slice.svg"),
            "MenuText": "Slice body with planes",
            "ToolTip": (
                "Select a body and one or more datum planes. "
                "The body is split along every plane and each piece "
                "becomes its own Body."
            ),
        }

    def IsActive(self):
        return App.ActiveDocument is not None

    def Activated(self):
        doc = App.ActiveDocument
        try:
            source, planes = core.resolve_selection(Gui.Selection.getSelection())
        except ValueError as exc:
            _error(str(exc))
            return

        doc.openTransaction("Slice body with planes")
        try:
            bodies = core.slice_to_bodies(doc, source, planes)
        except Exception as exc:  # noqa: BLE001 - report anything to the user
            doc.abortTransaction()
            _error("Slicing failed: %s" % exc)
            return
        doc.commitTransaction()

        App.Console.PrintMessage(
            "SliceTools: created %d bodies from '%s'.\n" % (len(bodies), source.Label)
        )
        Gui.Selection.clearSelection()
        for body in bodies:
            Gui.Selection.addSelection(body)


Gui.addCommand("SliceTools_SliceBody", SliceBodyCommand())

# Add future commands above this line and list them here.
COMMANDS = ["SliceTools_SliceBody"]
