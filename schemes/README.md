# Electromechanical diagrams

The diagrams with SVG files are generated from the source code and the rules by
[`tools/figures/make_all.py`](../tools/figures/make_all.py), in a dark theme matching GitHub's dark
mode. SVG files are vector and can be zoomed without loss. The three PNG-only diagrams at the top
of the table were drawn by the team.

| Diagram | PNG | SVG | Content |
|---|---|---|---|
| Hardware functional interconnect | [png](hardware_interconnect.png) | | parts grouped by function, link types, power distribution |
| Wiring and pin assignments | [png](wiring_pin_assignments.png) | | ToF XSHUT pins and I²C addresses, Pi 5 USB links, DYNAMIXEL bus |
| Wiring views | [png](wiring_views.png) | | pin-level wiring: Pico 2 sensors, U2D2 ↔ XL330 chain, Pi 5 USB ports |
| System topology | [png](system_topology.png) | [svg](system_topology.svg) | every board, sensor and actuator with its interface and a picture of the part |
| Vehicle dimensions | [png](vehicle_dimensions.png) | [svg](vehicle_dimensions.svg) | dimensioned side and top view (photo estimates) |
| Power distribution | [png](power_tree.png) | [svg](power_tree.svg) | battery → buck converters → 5 V rails; worst-case motor current |
| Pico 2 wiring / pinout | [png](pico_wiring_pinout.png) | [svg](pico_wiring_pinout.svg) | every used Pico pin, ToF addresses and XSHUT lines |
| Sensor layout and FoV | [png](sensor_layout_fov.png) | [svg](sensor_layout_fov.svg) | ToF positions and roles (schematic, not to scale) |
| Parking geometry | [png](parking_geometry.png) | [svg](parking_geometry.svg) | side-ToF placement justified with the field geometry |
| Control cascade | [png](control_cascade.png) | [svg](control_cascade.svg) | wall-distance / heading control loop |

**Estimated (not yet measured):** converter set points, disconnect and the sensor supply rail (see
[`docs/open-items.md`](../docs/open-items.md) H5 / H8).

<p align="center"><img src="system_topology.png" width="800"></p>
<p align="center"><img src="power_tree.png" width="800"></p>
