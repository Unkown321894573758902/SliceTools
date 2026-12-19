# SPDX-License-Identifier: LGPL-2.1-or-later
import os

import FreeCADGui as Gui

import slicetools_commands as _cmds


class SliceToolsWorkbench(Gui.Workbench):
    MenuText = "Slice Tools"
    ToolTip = "Custom tools for slicing and splitting bodies"
    Icon = os.path.join(_cmds.ICON_DIR, "slice.svg")

    def Initialize(self):
        self.appendToolbar("Slice Tools", _cmds.COMMANDS)
        self.appendMenu("Slice Tools", _cmds.COMMANDS)

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(SliceToolsWorkbench())
