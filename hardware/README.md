# Core One L heater hardware files

This folder contains the replacement plexiglass panel design, printable parts, and Pi-to-relay PCB source and Gerbers used for Core One L chamber heater build. See the [main README](../README.md#core-one-l-chamber-heater-hardware) for the build overview and electrical precautions.

This plexiglass [plexiglass sheet from Amazon](https://a.co/d/09DolNZh) was ordered for the replacement panel. Confirm the selected sheet size and thickness against the panel design before cutting.\n\nThe SVG uses a 20 × 16 inch canvas; the panel outline is smaller and offset within it. The two large circular openings measure 2.9 inches in diameter. Preserve the SVG's inch units and verify scale, material thickness, mounting positions, and fit before cutting.

| File | Purpose |
| --- | --- |
| `Plexi_cover_CoreOneL.svg` | Replacement top-right plexiglass panel layout |
| `HeaterShroud.stl` | Printed heater airflow shroud |
| `Case.stl` and `Lid.stl` | Printed case and lid supplied with the build |
| `Octoprint_Relay_Box_v3 v30.stl` | Printed Pi and relay box mount |
| `pi_to_relay_v8 (2).dip` | DipTrace PCB design |
| `pi_to_relay_v8_gerber.zip` | Gerber and drill package for the interconnect board |

OctoPrint case build: [Octoprint Enclosure Control Box on Printables](https://www.printables.com/model/242308-octoprint-enclosure-control-box). [Additional case build information in Drive](https://drive.google.com/drive/folders/1yx0brEe_qnBon6Wgc3wK97IyW_cHOmaJ), shared by Rick.\n\nThe STL files are provided as supplied; verify orientation, material suitability, and clearances against your installed heater. The PCB fabrication files do not replace a checked parts list or electrical inspection.
