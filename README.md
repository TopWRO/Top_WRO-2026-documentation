<a name="top"></a>

<h1 align="center">Top Scholar Engineers · WRO 2026 Future Engineers</h1>

<p align="center">
  <b>A behaviour-cloning self-driving car with a deterministic sensor-fusion safety net</b><br>
  Raspberry Pi 5 · Raspberry Pi Pico 2 · 2 × DYNAMIXEL XL330 · 6 × ToF · BNO085 · DonkeyCar CNN · height-aware pillar colour processing
</p>

<p align="center">
  <img src="https://img.shields.io/badge/WRO%202026-Future%20Engineers-1c5cab" alt="WRO 2026 Future Engineers">
  <img src="https://img.shields.io/badge/Raspberry%20Pi%205-main%20computer-c51a4a?logo=raspberrypi&logoColor=white" alt="Raspberry Pi 5">
  <img src="https://img.shields.io/badge/Pico%202-MicroPython-2b2b2b?logo=micropython&logoColor=white" alt="Pico 2 MicroPython">
  <img src="https://img.shields.io/badge/Python-3-3776ab?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/DonkeyCar-Keras%20CNN-ff6f00?logo=tensorflow&logoColor=white" alt="DonkeyCar / TensorFlow">
  <img src="https://img.shields.io/badge/OpenCV-RBF--SVM%20pillar%20heights-5c3ee8?logo=opencv&logoColor=white" alt="OpenCV">
  <img src="https://img.shields.io/badge/unit%20tests-42%20passing-1baf7a" alt="42 unit tests passing">
  <img src="https://img.shields.io/badge/license-MIT-1baf7a" alt="MIT license">
</p>

<p align="center">
  <a href="#1-overview">Overview</a> ·
  <a href="#3-vehicle-and-videos">Vehicle</a> ·
  <a href="#4-mobility-management">Mobility</a> ·
  <a href="#5-power-and-sense-management">Power &amp; Sense</a> ·
  <a href="#6-obstacle-management">Obstacles</a> ·
  <a href="#68-surprise-rule-height-aware-pillar-colour-processing">Surprise Rule</a> ·
  <a href="#8-testing-and-validation">Testing</a> ·
  <a href="#9-systems-engineering-constraints-trade-offs-and-risks">Systems</a> ·
  <a href="#11-build-and-reproduce">Build</a>
</p>

<p align="center"><img src="docs/assets/photos/overview_front_left.jpg" width="520" alt="The 2026 vehicle, front-left view"></p>

> [!NOTE]
> **Documentation status (2026-12-06).** Every diagram and chart in this repository is generated
> from our source code, recorded training data, calibration files or git history by the scripts in
> [`tools/figures/`](tools/figures). Values we have not measured on the car yet are **engineering
> estimates**, marked **est.** together with the method (photo scale, datasheet, timing model or
> scaling from a measurement on another machine). Track results are never estimated: §8.2 shows
> the test plan until the runs are logged. Every estimate and how to replace it by a measurement is
> listed in [`docs/open-items.md`](docs/open-items.md); the version history is [`CHANGELOG.md`](CHANGELOG.md).

---

## Table of Contents

1. [Overview](#1-overview)
2. [Team](#2-team)
3. [Vehicle and Videos](#3-vehicle-and-videos)
4. [Mobility Management](#4-mobility-management):
   [4.1 Design constraints](#41-design-constraints) · [4.2 Drive](#42-drive-and-gear-ratio) · [4.3 Steering](#43-steering) · [4.4 Chassis](#44-chassis-and-mechanical-iterations) · [4.5 Odometry](#45-motor-control-and-odometry)
5. [Power and Sense Management](#5-power-and-sense-management):
   [5.1 Architecture](#51-system-architecture) · [5.2 Power](#52-power-distribution-and-budget) · [5.3 Sensor selection](#53-sensor-selection-and-trade-offs) · [5.4 Placement](#54-sensor-placement-from-the-field-geometry) · [5.5 Sensor hub](#55-pico-2-sensor-hub) · [5.6 Wiring](#56-wiring) · [5.7 Calibration](#57-calibration-methods) · [5.8 Noise and failure handling](#58-noise-interference-and-failure-handling)
6. [Obstacle Management](#6-obstacle-management):
   [6.1 Strategy](#61-strategy) · [6.2 Open](#62-open-challenge) · [6.3 Obstacle](#63-obstacle-challenge) · [6.4 Wall following](#64-wall-following-cascade-control) · [6.5 Heading re-calibration](#65-heading-re-calibration-against-a-wall) · [6.6 Parking](#66-parallel-parking) · [6.7 AI pilot](#67-ai-pilot) · [6.8 Surprise Rule](#68-surprise-rule-height-aware-pillar-colour-processing) · [6.9 Edge cases](#69-edge-cases)
7. [Training Pipeline](#7-training-pipeline)
8. [Testing and Validation](#8-testing-and-validation)
9. [Systems Engineering: constraints, trade-offs and risks](#9-systems-engineering-constraints-trade-offs-and-risks)
10. [Engineering Journal](#10-engineering-journal)
11. [Build and Reproduce](#11-build-and-reproduce)
12. [Repository Structure](#12-repository-structure)
13. [Lessons Learned and Next Steps](#13-lessons-learned-and-next-steps)
14. [License and Acknowledgements](#14-license-and-acknowledgements)

---

## 1. Overview

Our vehicle combines two kinds of control. A **convolutional neural network**, trained by
behaviour cloning on **265,305 human-driven frames**, drives the laps. It handles the randomised
walls and the red and green pillars, which are hard to describe with hand-written rules.
**Deterministic, sensor-based primitives** take over wherever precision matters more than
adaptability: leaving the parking lot, counting laps, re-zeroing the heading against a wall,
following the wall and parallel parking.

For the **2026 Surprise Rule** (one pillar is replaced by a 50 mm or 150 mm pillar of the
opposite colour), an image stage runs *in front of* the network. It measures each pillar's
height from its shape in the image and repaints a non-standard pillar in its **original**
colour, so the network keeps seeing the situation it was trained for.

**Vehicle at a glance**

| | |
|---|---|
| Main computer | Raspberry Pi 5 (Python 3, DonkeyCar) |
| Sensor co-processor | Raspberry Pi Pico 2 (RP2350, MicroPython, dual-core) |
| Drive | DYNAMIXEL XL330-M288-T, velocity mode, 1 : 3 gear-up, rear wheels |
| Steering | DYNAMIXEL XL330-M288-T, position mode, ±40°, front wheels |
| Chassis | LEGO Technic beams, pins and axles |
| Vision | LoveRPi 5 MP camera, 170° wide-angle lens (CSI), 320 × 240 → 160 × 120, locked exposure |
| Distance | 6 × ToF (1 × VL53L4CX, 5 × VL53L4CD) |
| Heading | BNO085 (UART-RVC), unwrapped continuous yaw |
| Floor colour | TCS34725 with LED |
| Power | 3 × 18650 Li-ion in series (Molicel P30B, 10.8 V nominal) → 2 × adjustable CC/CV buck converter → 5 V |
| Size / mass | ≈ 230 × 120 × 200 mm, ≈ 0.9 kg (**est.** from the photos, §4.4; limits 300 × 200 × 300 mm, 1.5 kg) |

**What is new in 2026** (compared with our [2025 World Finals car](#10-engineering-journal))

| 2025 (V2.0) | 2026 (V3) |
|---|---|
| LEGO motors on a Build HAT | **DYNAMIXEL XL330** smart servos on one TTL bus |
| Sensors read by the Pi | **Pico 2 sensor hub**, dual-core, 20 Hz stream |
| 4 × VL53L0X | **6 × VL53L4CD/CX**, paired side sensors |
| Sense HAT gyro + ZUPT | **BNO085** + wall-based heading re-calibration |
| Many threads per port | **one I/O thread** owns every port |
| Monolithic scripts | **core library + short run scripts** |
| ~200k frames | **265,305 frames** in 85 tubs, separate CW/CCW models |
| colour = colour | **height-aware colour processing** (Surprise Rule) |

<p align="center"><img src="docs/assets/figures/system_topology.png" width="900" alt="System hardware topology"></p>

**The blocks above on the real car.** Each photo is labelled with the name of its block in the
diagram. All photos were taken on 2026-12-06 with the parts installed.

<table>
  <tr>
    <td align="center" width="50%"><b>Raspberry Pi 5</b> + <b>Sense HAT</b><br>installed<br><img src="docs/assets/photos/sense_hat_installed.jpg" width="400" alt="Raspberry Pi 5 with Sense HAT"></td>
    <td align="center" width="50%"><b>Camera (CSI)</b><br>LoveRPi 5 MP, 170°, on the front mast<br><img src="docs/assets/photos/camera_mount.jpg" width="400" alt="Camera on the front mast"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><b>6 × ToF distance</b><br>L1 shown (VL53L4CD), installed<br><img src="docs/assets/photos/tof_installed.jpg" width="400" alt="Side ToF sensor"></td>
    <td align="center" width="50%"><b>TCS34725 colour</b><br>installed<br><img src="docs/assets/photos/color_sensor.jpg" width="400" alt="Colour sensor"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><b>XL330-M288-T ID 2</b><br>steering, underside<br><img src="docs/assets/photos/steering.jpg" width="400" alt="Steering servo and linkage"></td>
    <td align="center" width="50%"><b>XL330-M288-T ID 1</b><br>drive, rear differential, underside<br><img src="docs/assets/photos/drivetrain.jpg" width="400" alt="Rear drive axle"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><b>Power distribution</b><br>3 × 18650 battery holder<br><img src="docs/assets/photos/battery.jpg" width="400" alt="Battery holder"></td>
    <td align="center" width="50%"><b>Power distribution</b><br>2 × buck converter<br><img src="docs/assets/photos/power.jpg" width="400" alt="Buck converters"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><b>Raspberry Pi Pico 2</b><br>product photo<br><img src="docs/assets/components/raspberry_pi_pico.jpg" width="340" alt="Raspberry Pi Pico"></td>
    <td align="center" width="50%"><b>BNO085 IMU</b><br>product photo (Adafruit 4754)<br><img src="docs/assets/components/bno085.jpg" width="340" alt="Adafruit BNO085"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><b>ROBOTIS U2D2</b><br>product photo<br><img src="docs/assets/components/u2d2.jpg" width="340" alt="ROBOTIS U2D2"></td>
    <td align="center" width="50%"><b>XL330-M288-T</b><br>product photo<br><img src="docs/assets/components/dynamixel_xl330.jpg" width="300" alt="DYNAMIXEL XL330-M288-T"></td>
  </tr>
</table>

What the camera actually sees is shown in §6.7 (real 160 × 120 training frames), and the car
driving is in the two videos in §3. The Pico 2, the BNO085 and the U2D2 sit inside the frame and
are shown as product photos (the Pico pictured is a Pico H; the Pico 2 has the same shape and
pinout). Close-ups of these three parts on the car are still to be taken ([`docs/photo-checklist.md`](docs/photo-checklist.md)).

<p align="right"><a href="#top">↑ back to top</a></p>

## 2. Team

### Official team photo

<p align="center"><img src="t-photos/official.jpg" width="680" alt="Official team photo"><br>
<sub>From left: Ruling Liu, Hanyu Liu, Zhengyi Jin, with the 2026 car and our 2025 US National Champion flag.</sub></p>

### Members

<table>
  <tr>
    <td align="center" width="50%"><img src="t-photos/zhengyi.jpg" height="320" alt="Zhengyi Jin with the 2026 car"><br><sub>Zhengyi Jin with the 2026 car</sub></td>
    <td align="center" width="50%"><img src="t-photos/hanyu.jpg" height="320" alt="Hanyu Liu"><br><sub>Hanyu Liu</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="t-photos/ruling_2.jpg" height="320" alt="Ruling Liu at the competition"><br><sub>Ruling Liu at the competition</sub></td>
    <td align="center" width="50%"><img src="t-photos/coach.jpg" height="320" alt="Coach Fei Guo"><br><sub>Fei Guo (coach)</sub></td>
  </tr>
</table>

| Member | School | Focus in the project |
|---|---|---|
| **Zhengyi Jin** | Chino Hills High School | AI pilot, autonomous-driving algorithms, Python |
| **Hanyu Liu** | Fairmont Preparatory Academy | overall rules analysis and planning, data collection and analysis |
| **Ruling Liu** | Mt. San Antonio College | programming, testing and calibration, strategy |
| **Fei Guo** (coach) | | robotics coach (WRO Robot Mission and Future Engineers) |

Team *Top Scholar Engineers* (GitHub organisation **TopWRO**), Chino Hills, California, USA. In
the 2025 season we won the **US National Championship (July 2025)** and competed at the **WRO
International Final in Singapore (November 2025)**. In 2026 we competed at the **Chicago
Affiliate Cup (August 2026)**, which is where the `AFI_CUP_*` file names come from, and
qualified as part of the USA delegation (US Engineering League) for the **WRO International
Final 2026 in San Juan, Puerto Rico (December 8–10, 2026)**.

### Team fun photo

<table>
  <tr>
    <td align="center" width="50%"><img src="t-photos/funny_zhengyi.jpg" height="360" alt="Team fun photo: Zhengyi Jin in the same pose as Jensen Huang"><br><sub><b>Team fun photo</b>: Zhengyi Jin, same pose as Jensen Huang</sub></td>
    <td align="center" width="50%"><img src="t-photos/funny_hanyu.jpg" height="360" alt="Team fun photo: Hanyu Liu"><br><sub><b>Team fun photo</b>: Hanyu Liu</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="t-photos/funny_ruling.jpg" height="360" alt="Team fun photo: Ruling Liu"><br><sub><b>Team fun photo</b>: Ruling Liu</sub></td>
    <td width="50%"></td>
  </tr>
</table>

<p align="right"><a href="#top">↑ back to top</a></p>

## 3. Vehicle and Videos

<table>
  <tr>
    <td align="center" width="50%"><b>Front</b><br><img src="v-photos/front.jpg" width="330"></td>
    <td align="center" width="50%"><b>Back</b><br><img src="v-photos/back.jpg" width="350"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><b>Left</b><br><img src="v-photos/left.jpg" width="400"></td>
    <td align="center" width="50%"><b>Right</b><br><img src="v-photos/right.jpg" width="400"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><b>Top</b> (front points right)<b></b><br><img src="v-photos/top.jpg" width="400"></td>
    <td align="center" width="50%"><b>Bottom</b> (car on its rear bumper, front at the top)<b></b><br><img src="v-photos/bottom.jpg" width="330"></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center" width="50%"><b>Front-left</b><br><img src="docs/assets/photos/overview_front_left.jpg" width="400"></td>
    <td align="center" width="50%"><b>Front-right</b><br><img src="docs/assets/photos/overview_front_right.jpg" width="400"></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><b>Open Challenge</b><br>
      <a href="https://youtu.be/cFwS7pdmfbg"><img src="https://img.youtube.com/vi/cFwS7pdmfbg/hqdefault.jpg" width="400" alt="Open Challenge video"></a><br>
      <a href="https://youtu.be/cFwS7pdmfbg">youtu.be/cFwS7pdmfbg</a></td>
    <td align="center"><b>Obstacle Challenge with parking</b><br>
      <a href="https://youtu.be/-YdJCILUiFs"><img src="https://img.youtube.com/vi/-YdJCILUiFs/hqdefault.jpg" width="400" alt="Obstacle Challenge video"></a><br>
      <a href="https://youtu.be/-YdJCILUiFs">youtu.be/-YdJCILUiFs</a></td>
  </tr>
</table>

Both links are also listed in [`video/video.md`](video/video.md).

<p align="right"><a href="#top">↑ back to top</a></p>

## 4. Mobility Management

### 4.1 Design constraints

Every mobility decision below is checked against these limits:

| Constraint | Value | Source | Consequence for the design |
|---|---|---|---|
| Vehicle size | ≤ 300 × 200 mm, ≤ 300 mm high | rules 11.1 | a narrow car leaves room in the 600 mm corridor and in the 200 mm wide parking lot |
| Vehicle mass | ≤ 1.5 kg | rules 11.2 | worst case used for the force budget in §4.2 |
| Round time | 3 min for 3 laps | rules | needs ≥ 0.16 m/s average speed (§4.2) |
| Corridor width | 1000 mm or 600 mm (± 100 mm) | rules | steering lock and turning radius, side-ToF range |
| Parking lot | 200 mm wide, 1.5 × car length long | rules | short car = short lot; parking needs centimetre accuracy |
| Reverse driving | needed for parking | task | drive motor must work in both directions with the same accuracy |
| Supply | one 5 V rail per subsystem | §5.2 | both motors must run at 5 V |

### 4.2 Drive and gear ratio

<table>
<tr>
<td width="240" align="center"><img src="docs/assets/components/dynamixel_xl330.jpg" width="220" alt="DYNAMIXEL XL330-M288-T, front"><br><sub>front (horn side)</sub><br><br><img src="docs/assets/components/dynamixel_xl330_side.jpg" width="220" alt="DYNAMIXEL XL330-M288-T, side"><br><sub>side (3-pin TTL connector)</sub></td>
<td>

**ROBOTIS DYNAMIXEL XL330-M288-T, ID 1, velocity mode**

- 5.0 V: no-load speed **103 rpm**, stall torque **0.52 N·m** at 1.47 A; 288.35 : 1 gearhead; 18 g
- 12-bit contactless absolute encoder, 4096 counts per revolution, multi-turn position
- TTL half-duplex bus, DYNAMIXEL Protocol 2.0, 57,600 bps on our car
- Velocity commands in units of 0.229 rpm; the software caps the target at 100 rpm
- Hardware-error register (overload, overheating, voltage, encoder)
- [e-Manual](https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/)

</td>
</tr>
</table>

**Why we chose it instead of LEGO motors (2025).** Moving to DYNAMIXEL gives us four things.
First, *closed-loop velocity control inside the motor*, so the commanded speed holds when the
battery voltage or the load changes. Second, an *absolute multi-turn encoder* that we use as
odometry. Third, *one shared bus* for drive and steering. Fourth, *self-diagnosis*: our start-up
routine reads the Hardware Error Status register, then reboots and reconfigures a faulted motor
before the run. The cost is torque, so the drive is geared **up** 1 : 3: one motor revolution
gives three wheel revolutions.

**Torque and speed reasoning: why 1 : 3.**

<p align="center"><img src="docs/assets/figures/gear_ratio_tradeoff.png" width="900" alt="Gear ratio trade-off"></p>

The calculation uses the datasheet values at 5 V and a rear-wheel diameter of **D = 62.4 mm**:
the rear tyres are LEGO 62.4 × 20 tyres, and the size is moulded on the tyre wall (readable in
v-photos/left.jpg).

```math
n_\text{wheel} = G\,n_\text{motor},\qquad
v = \frac{\pi D\,n_\text{wheel}}{60},\qquad
T_\text{wheel} = \frac{T_\text{motor}}{G},\qquad
F = \frac{2\,T_\text{wheel}}{D}
```

| Gear-up $G$ | $v$ at the Obstacle AI limit (35 rpm motor) | $v$ at the software cap (100 rpm) | stall force $F$ |
|---|---|---|---|
| 1 : 1 | 0.11 m/s too slow (below 0.16 m/s) | 0.33 m/s | 16.7 N |
| 1 : 2 | 0.23 m/s | 0.65 m/s | 8.3 N |
| **1 : 3 (ours)** | **0.34 m/s** | **0.98 m/s** | **5.6 N** |
| 1 : 4 | 0.46 m/s | 1.31 m/s | 4.2 N |

- **Speed requirement.** Three laps on the narrow-corridor centre line are 3 × 9.6 m = 28.8 m.
  In 180 s that needs **≥ 0.16 m/s on average**, before unparking, parking and slow corners. The
  Obstacle build limits the CNN to 35 % of full throttle, so at 1 : 1 the car could
  not finish in time. 1 : 3 gives about 2× speed margin at the same throttle.
- **Force requirement.** The worst-case car (1.5 kg, rule limit) needs about 0.44 N against
  rolling resistance (assumed $c_{rr}$ = 0.03) plus 1.5 N to accelerate at 1 m/s², about 1.9 N
  in total. At 1 : 3 the stall force is 5.6 N, so even this worst case uses only about 35 % of
  stall torque (≈ 2.9× margin). 1 : 4 would leave a 2.2× margin and push the continuous load
  towards 50 % of stall, where small servos heat up quickly. **1 : 3 doubles the speed margin while
  keeping almost a 3× force margin**, the best balance of the two. Our real car (≈ 0.9 kg,
  est.) needs only about 1.2 N, a 4.8× margin.
- **Differential.** The drive shaft from ID 1 ends in a LEGO differential on the rear axle
  (photo in §4.3). In the tight corners of the narrow corridor the inner and outer rear wheels
  travel different distances; a solid axle would scrub one tyre and push the car wide. The
  odometry in §4.5 therefore measures the **average** of the two rear wheels, which is the
  distance travelled by the centre of the axle.
- **Speed cap.** The software caps the motor at 100 rpm (below the 103 rpm no-load speed). In
  velocity mode the motor can then still hold its target speed under load.

### 4.3 Steering

**DYNAMIXEL XL330-M288-T, ID 2, position mode.** It turns the small front wheels (rear-wheel
drive, front-wheel steering). The software maps a steering command $u\in[-1,1]$ to a goal
position:

```math
\delta = 40^\circ\cdot \mathrm{clip}\!\left(1.1\,u,\,-1,\,1\right),\qquad
p_\text{goal} = 2016 + \delta\cdot\frac{4096}{360^\circ}
```

`2016` is the calibrated straight-ahead position (`DXL_STEER_CENTER_POS`, §5.7) and `1.1` is the
global steering gain `ANGLE_OFFSET`. A goal position is only re-sent when it changes, which keeps
the shared bus free for odometry reads.

**Linkage (from the underside photo).** The servo horn drives a short drop link, which moves one
transverse tie rod that connects both front wheel hubs. Both wheels therefore turn by the same
angle (parallel steering, no Ackermann geometry). With the small 30.4 mm front wheels and low
speeds the resulting tyre scrub in corners is small. For a bicycle model with wheelbase
$L \approx 110$ mm (est., §4.4) the turning radius is

```math
R = \frac{L}{\tan\delta_\text{wheel}} \approx \frac{0.11\ \text{m}}{\tan 40^\circ} \approx 0.13\ \text{m}
```

if the linkage passes the full 40° to the wheels. **Estimated wheel angle at full command:
30–40°** (est.): in the underside photo the servo horn and the knuckle arms are of similar length,
so the linkage passes the servo angle roughly 1 : 1, and the drop link loses a few degrees at the
ends of its travel. With 35° the radius is $0.11/\tan 35^\circ \approx 0.16$ m, a turning circle
of about 0.4 m including the car width. Both ends of the range are far tighter than the 600 mm
narrow corridor needs.

**Why a position-mode servo for steering?** A position servo holds the commanded angle against
the self-centring force of the tyres without any software loop. Our 2025 LEGO steering needed
two control modes, `run_to_position` for small angles and constant speed for large ones, and
quantised the angle to 10° steps. The XL330 resolves 0.088° per count.

<table>
  <tr>
    <td align="center"><img src="docs/assets/photos/steering.jpg" width="440" alt="Steering servo and linkage"></td>
    <td align="center"><img src="docs/assets/photos/drivetrain.jpg" width="400" alt="Rear drive axle with differential"></td>
  </tr>
</table>

### 4.4 Chassis and mechanical iterations

The chassis is built from **LEGO Technic** beams, pins and axles, as in 2025. LEGO lets us
move a sensor mount or the battery in minutes during testing. It is less rigid than a printed
or cut plate, so we brace the frame with cross beams under the electronics deck and mount every
ToF directly on a beam rather than on a cantilever.

| Dimension | Value | How we got it |
|---|---|---|
| Length × width × height | **≈ 230 × 120 × 200 mm** (est.) | photo scale, see below |
| Wheelbase | ≈ 110 mm (est.) | v-photos/left.jpg |
| Track, rear / front (wheel centres) | ≈ 95 mm / ≈ 90 mm (est.) | v-photos/back.jpg, front.jpg |
| Rear (drive) wheels | LEGO tyre **62.4 × 20 mm** | size moulded on the tyre |
| Front (steered) wheels | LEGO tyre **30.4 × 14 mm** | size moulded on the tyre |
| Mass | **≈ 0.9 kg** (est.) | sum of the parts, table below |
| Construction | LEGO Technic; identified parts in [`models/parts-identified.csv`](models/parts-identified.csv), about 200–300 parts (est. from the ≈ 400 g frame mass) | |

<p align="center"><img src="docs/assets/figures/vehicle_dimensions.png" width="900" alt="Dimensioned side and top view"></p>

**How we estimated the size.** We could not measure the car before this update, so we used
parts of known size in the photos as rulers: the 25.4 mm wide Adafruit ToF boards and the
62.4 mm rear tyres. Both give the same scale (about 5.7 px/mm in v-photos/left.jpg), and the
two side ToF boards come out 14.5 cm apart, within 3 mm of the 14.8 cm in the code. The
estimates are accurate to about ±10 mm; all of them are well inside the 300 × 200 × 300 mm limit.
Calliper and scale values replace them as soon as we have them (H2).

| Part | Mass (est.) |
|---|---|
| LEGO Technic frame, wheels and gears | ≈ 400 g |
| 3 × Molicel P30B 18650 cells + holder | ≈ 160 g |
| Raspberry Pi 5 + Sense HAT + camera | ≈ 90 g |
| 2 × buck converter with display | ≈ 70 g |
| 2 × XL330-M288-T + U2D2 | ≈ 45 g |
| Pico 2 + carrier, 6 ToF, BNO085, TCS34725 | ≈ 45 g |
| Cables | ≈ 60 g |
| **Total** | **≈ 0.87 kg** |

**Layout (left photo, front on the left).** Small front wheels steered by ID 2. Large rear
wheels driven by ID 1 through a differential. Raspberry Pi 5 and the Pico 2 in the middle deck, the two buck converters
on the top deck, the camera on a mast above the front, side ToF pairs on the lowest beam row and
the front ToF centred on the bumper.

**How the mechanics changed, and why.**

| Version | Drive | Steering | What we learned on the track | Change made |
|---|---|---|---|---|
| V1.0 (Jul 2025, US Nationals) | 1 RC brushed motor + ESC, open-loop PWM | RC servo via PCA9685 | inconsistent steering angles; no reverse for parking; crashes at 50–70 % throttle | closed-loop motors, reverse driving |
| V2.0 (Nov 2025, Singapore) | 2 LEGO motors, Build HAT, 25–40 % throttle | LEGO motor, 10° steps, two control modes | stable but slow; quantised steering; motors and sensors on separate threads fought over ports | servo-grade actuators on one bus |
| **V3 (2026)** | **XL330 velocity mode + 1 : 3 gear-up** | **XL330 position mode, 0.088° resolution** | needs gear-up for speed (§4.2); one I/O owner for the bus | current design |

<p align="center"><img src="docs/assets/figures/sensor_layout_fov.png" width="560" alt="Sensor layout and field of view"></p>

### 4.5 Motor control and odometry

<table>
<tr>
<td width="240" align="center"><img src="docs/assets/components/u2d2.jpg" width="220" alt="ROBOTIS U2D2"><br><sub>ROBOTIS U2D2 (product photo)</sub></td>
<td>

**ROBOTIS U2D2: USB to DYNAMIXEL bus.** The Pi 5 reaches both XL330s through one U2D2 on
`/dev/ttyUSB0`: USB on one side, the half-duplex TTL bus on the other (Protocol 2.0,
57,600 bps). The U2D2 only carries data, it does **not** power the motors; the motor rail comes
from its own buck converter (§5.2). It weighs about 9 g.
[e-Manual](https://emanual.robotis.com/docs/en/parts/interface/u2d2/)

</td>
</tr>
</table>

A dedicated thread, `UnifiedRobotIO`, is the only code that talks to the U2D2. Every 50 ms it
writes the newest steering target, writes the newest velocity target and reads the drive motor's
multi-turn position. The position increments are integrated into **wheel-equivalent degrees**,
the distance unit used by every motion primitive:

```math
\theta_\text{wheel} = 3\cdot\frac{360^\circ}{4096}\sum_k \Delta p_k ,
\qquad |\Delta p_k| < 10^5 \ \text{(glitch rejection)}
```

so `run_distance = 3000` means 3000° of wheel rotation, or $\tfrac{3000}{360}\pi D \approx 1.63$ m
of travel with D = 62.4 mm.

<p align="right"><a href="#top">↑ back to top</a></p>

## 5. Power and Sense Management

### 5.1 System architecture

The Raspberry Pi 5 runs everything that needs computing power: camera, colour processing, CNN
inference and motion control. All low-level sensor timing runs on a **Raspberry Pi Pico 2**,
which streams one complete sensor frame every 50 ms over USB. This keeps the Pi's Python
threads away from time-critical I2C and UART work. See [`docs/software.md`](docs/software.md)
for the thread model.

<table>
  <tr>
    <td align="center" width="50%"><b>Raspberry Pi 5 + Sense HAT</b> (installed)<br><img src="docs/assets/photos/sense_hat_installed.jpg" width="360"></td>
    <td align="center" width="50%"><b>Camera mount</b> (LoveRPi 5 MP 170°, front mast)<br><img src="docs/assets/photos/camera_mount.jpg" width="380"></td>
  </tr>
</table>

**Hardware functional interconnect.** The same parts grouped by function: vision and sensors on
the left, computing and the user interface in the middle, motion control on the right and the
power distribution below. Line colours mark the kind of link (host and video, soldered sensor
signals, motor bus, power).

<p align="center"><img src="schemes/hardware_interconnect.png" width="900" alt="Hardware functional interconnect"></p>

<p align="center"><img src="docs/assets/figures/software_architecture.png" width="880" alt="Software architecture"></p>

### 5.2 Power distribution and budget

<p align="center"><img src="docs/assets/figures/power_tree.png" width="880" alt="Power distribution"></p>

<table>
<tr>
<td width="44%"><img src="docs/assets/photos/battery.jpg" alt="Battery holder"><br><img src="docs/assets/photos/power.jpg" alt="Power stage"></td>
<td>

**Why two regulated rails.** Both XL330s, the Pi 5 and its peripherals all run at 5 V. A
stalled or reversing motor draws a current step of up to 1.47 A per servo. Feeding the Pi from
the same converter would let that step pull the Pi's rail down and reboot the computer
mid-run. Two adjustable CC/CV buck converters separate the motor rail from the computer rail.
Their displays let us check the set voltage and the actual current before every run without a
multimeter.

**Battery.** Three **Molicel INR18650-P30B** Li-ion cells (3.6 V, 2.85 Ah each, printed on the
cells) in a 3-cell holder on the left side of the car, wired in series (3S): 12.6 V full,
10.8 V nominal, about 9 V near empty, **≈ 31 Wh**. The 2025 car needed a separate USB power bank
for the Pi. In 2026 the two buck converters step the pack down to 5 V, so one battery powers
everything. A buck converter needs input headroom above its output; 3S stays far above 5 V over
the whole discharge range, a single cell (3.0–4.2 V) would not. The P30B is a high-drain cell,
so the 3 A motor worst case below is a small load for it. Converter A feeds the Pi 5 and
converter B the DYNAMIXEL bus (design intent of the two rails). No separate switch or fuse is
visible in the photos; the pack is connected through the DC barrel plug on top of the car, which
serves as the disconnect (est. from the photos). A 5 A fuse at the pack is our recommended addition.

</td>
</tr>
</table>

**What is confirmed and what is not.** The power tree above is drawn from the photos and the code.
This table separates what we have seen on the car from what still needs a multimeter:

| Connection or value | Status | Evidence |
|---|---|---|
| 3 × Molicel INR18650-P30B in one 3-cell holder | confirmed | cell labels in `battery.jpg` |
| Cells in series (3S, 10.8 V nominal) | inferred | standard wiring of a 3-cell holder; check with a voltmeter (should read 9–12.6 V) |
| Two adjustable CC/CV buck converters with V/A displays | confirmed | `top.jpg`, `power.jpg` |
| Converter A → Pi 5, converter B → DYNAMIXEL bus | design intent | separate rails described in §5.2 |
| Set points: A 5.1 V / 5 A limit, B 5.0 V / 3 A limit | est. (recommended) | 5.1 V covers the cable drop to the Pi 5; 3 A is above the 2.94 A double-stall case |
| No separate switch or fuse; DC barrel plug as disconnect | est. from photos | no switch or fuse holder visible in the six views |
| Pico 2 and its sensors powered from the Pi's USB port | confirmed | single USB link Pi ↔ Pico (§5.5) |
| Sensors on the Pico 3V3(OUT) rail, pin 36 | est. | wiring views in §5.6; the Adafruit breakouts run on 3–5 V; ≈ 60–80 mA load (one ToF ranging at a time + IMU + colour LED), well below the Pico regulator's 300 mA |
| U2D2 carries data only, no motor power | confirmed | ROBOTIS e-Manual |
| Currents of the Pi rail and the XL330s | est. | next table |

**Design budget (datasheet worst case) and estimated running values.**

| Consumer | Rail | Design value | Source | Typ. / peak (est.) |
|---|---|---|---|---|
| Raspberry Pi 5 + camera + Sense HAT | 5 V | rail sized for 5 A (25 W) | official Pi 5 supply spec (5 V / 5 A) | 1.4 A / 2.0 A (7 W / 10 W): CNN on all four cores plus camera |
| Pico 2 + 6 ToF + BNO085 + TCS34725 | 5 V USB from Pi → 3.3 V | small, inside the Pi's USB budget | supplied from the Pi's USB port | 0.08 A / 0.12 A |
| XL330 ID 1 (drive) | 5 V | 1.47 A stall | e-Manual | 0.3 A cruising / 1.0 A when starting or reversing |
| XL330 ID 2 (steering) | 5 V | 1.47 A stall | e-Manual | 0.1 A holding / 0.6 A on a fast full-lock move |
| **Motor rail, worst case** | 5 V | **2.94 A → 14.7 W** | both servos stalled | converter current limit must exceed this |

The runtime follows from the capacity $C$, voltage $V_\text{bat}$ and converter efficiency
$\eta$:

```math
t_\text{run} = \frac{C\cdot V_\text{bat}\cdot\eta}{\sum_i V_i I_i}
\approx \frac{2.85\ \text{Ah}\cdot 10.8\ \text{V}\cdot 0.9}{\approx 10\ \text{W}} \approx 2.8\ \text{h}
```

The 10 W load is the sum of the estimated typical values in the table above (Pi 5 rail about 7 W,
sensors about 0.4 W, servos about 2 W on average, rounded up). Even at the 25 W + 14.7 W worst case the pack lasts about
40 minutes, more than ten 3-minute rounds, so one charge covers a whole competition day of
practice runs plus rounds.

How we will measure (M1): the motor currents come from the XL330 `Present Current` register,
which reads in 1 mA steps without extra hardware. The Pi rail current comes from the
converter display during a full Obstacle run.

### 5.3 Sensor selection and trade-offs

<table>
<tr><th>Sensor</th><th>Interface</th><th>Configuration in our code</th><th>Used for</th></tr>
<tr><td><b>Camera</b> LoveRPi 5 MP, 170° wide-angle</td><td>CSI → Pi 5</td>
<td>320 × 240 @ 30 fps, resized to 160 × 120; AWB off with gains (1.2, 1.5), ISO 100, shutter 15 ms, exposure locked</td>
<td>CNN input (laps, pillars), pillar heights</td></tr>
<tr><td><b>VL53L4CX</b> ToF (F)</td><td>I2C1 @ 0x2A, XSHUT GP20</td>
<td>40 ms timing budget, σ ≤ 45 mm, min. signal 0.01 MCPS</td><td>front stop distance (up to 6 m range)</td></tr>
<tr><td><b>VL53L4CD</b> ToF × 5 (R1 R2 B L2 L1)</td><td>I2C1 @ 0x2B–0x2F, XSHUT GP21/18/19/16/17</td>
<td>40 ms budget, σ ≤ 45 mm, min. signal 0.02 MCPS; valid range status 4/7/9</td><td>wall distance and angle, parking detection, rear stop</td></tr>
<tr><td><b>BNO085</b> IMU</td><td>UART0 RVC, 115200 baud, GP1</td>
<td>19-byte RVC frames, checksum checked, yaw unwrapped to a continuous angle</td><td>heading hold, turns, lap counting</td></tr>
<tr><td><b>TCS34725</b> colour</td><td>I2C0 @ 0x29, GP4/GP5, LED GP6</td>
<td>24 ms integration, 4× gain, raw R/G/B/C</td><td>streamed for floor-line detection (not yet used by the run scripts)</td></tr>
<tr><td><b>Sense HAT</b></td><td>Pi 5 40-pin header</td>
<td>joystick + 8 × 8 LED matrix</td><td>CW/CCW confirmation and start-up status</td></tr>
</table>

<table>
  <tr>
    <td align="center" width="50%"><b>Camera</b>: LoveRPi 5 MP, 170° lens, module front<br><img src="docs/assets/components/camera_module.jpg" width="360" alt="Camera module front"><br><sub>CSI ribbon at the bottom; the wide lens sees both walls at once</sub></td>
    <td align="center" width="50%"><b>BNO085 IMU</b>: Adafruit 4754 breakout<br><img src="docs/assets/components/bno085.jpg" width="360" alt="Adafruit BNO085 breakout"><br><sub>25.6 × 22.7 mm, 2.5 g; we use its UART-RVC mode (finished yaw at 100 Hz)</sub></td>
  </tr>
</table>

**We chose X instead of Y because…**

| Need | Chosen | Rejected | Reason |
|---|---|---|---|
| wall distances | 6 × single-zone ToF | 2D LiDAR | calibrated distance with no point-cloud processing on the Pi; a fraction of the cost and mass. Price: 18° FoV and ~3.7 Hz per sensor (handled in §5.5 and §6.4) |
| wall distances | ToF | ultrasonic | the 100 mm high wall is a narrow target; ultrasonic cones (~30°) also see the floor and pillars |
| front sensor | VL53L4CX | VL53L4CD | up to 6 m range (CD: 1.3 m) for long straights; same driver family and footprint |
| heading | BNO085 (on-chip fusion, RVC) | Sense HAT gyro + ZUPT (2025) | the 2025 integration ran in a 300 Hz Pi thread and still drifted < 2°/min; the BNO085 fuses on-chip and sends finished yaw frames |
| camera | 170° wide-angle | standard 62° lens | sees the inner and outer walls and the next pillar at the same time; the fisheye distortion is learned by the CNN and calibrated out of the pillar features (§6.8) |
| sensor timing | Pico 2 co-processor | GPIO/I2C on the Pi | Python threads on the Pi are not real-time; the Pico guarantees the round-robin timing |

### 5.4 Sensor placement from the field geometry

<p align="center"><img src="docs/assets/figures/parking_geometry.png" width="900" alt="Parking geometry"></p>

- **Two sensors per side, 14.8 cm apart.** With one side sensor, a reading change could mean
  "closer to the wall" or "turned towards the wall". With two, the difference gives the angle
  ($1$ cm difference $= 3.9°$), see §6.5. The parking element is only 2 cm thick and 20 cm long.
  14.8 cm is short enough that the leading sensor reaches the element while the trailing one
  still measures the plain wall.
- **Stop margin from the geometry.** At the wall target $d^\ast$ = 32 cm the leading sensor
  reads 32 − 20 = 12 cm when it passes the element. The difference of 20 cm is 5 cm above the
  15 cm trigger, so ±5 cm of wall-distance error cannot hide the element. Along a plain wall the
  difference stays near 0, so a false trigger would need a 15 cm error.
- **Front and rear on the centre line.** The parking approach reverses until B < 45 cm and
  B < 15 cm, and the final manoeuvre until B < 6 cm. Centred sensors read nearly the same whether
  the car is slightly turned left or right.
- **Height.** All ToFs sit low, well below the 100 mm wall top, so the 18° cone stays on the
  wall and does not look over it. Estimated from the photos: side pairs ≈ 68 mm, front ≈ 50 mm,
  rear ≈ 60 mm above the floor (est., H7). At the 32 cm wall target the cone is
  2 · 320 · tan 9° ≈ 10 cm wide, so its centre and most of its area stay on the 100 mm wall.
- **Camera on a mast above the front axle**, lens about 160 mm above the floor and tilted down by
  roughly 30° (est. from v-photos/left.jpg), so the wide-angle lens sees both walls and pillars
  2–3 sections ahead while the car body stays out of the image.

<table>
  <tr>
    <td align="center"><img src="docs/assets/photos/tof_side_pair.jpg" width="440" alt="Side ToF pair"></td>
    <td align="center"><img src="docs/assets/photos/tof_front_back.jpg" width="440" alt="Front and rear ToF"></td>
  </tr>
</table>

### 5.5 Pico 2 sensor hub

<p align="center"><img src="docs/assets/components/raspberry_pi_pico.jpg" width="300" alt="Raspberry Pi Pico"><br>
<sub>Raspberry Pi Pico board family (product photo; the Pico 2 uses the same 51 × 21 mm board and pinout).</sub></p>

<p align="center"><img src="docs/assets/figures/pico_tof_timing.png" width="820" alt="ToF timing"></p>

- **Core 0** owns USB. It reads commands, decodes the IMU, reads the colour sensor and prints one
  labelled frame every 50 ms.
- **Core 1** owns I2C1 and the six XSHUT lines. At start-up it wakes the sensors one at a time at
  the default address `0x29` and moves each to its own address (`0x2A`–`0x2F`). After that it
  ranges them **strictly round-robin**. Only one sensor emits at a time, which rules out optical
  cross-talk between neighbours.
- The cores share data only through a short lock-protected mailbox. No I/O happens while the lock
  is held.

```math
f_\text{ToF} \approx \frac{1000\ \text{ms}}{6\,(T_b + T_\text{read} + T_\text{guard})} = \frac{1000}{6\cdot 45} \approx 3.7\ \text{Hz}
```

The budgets can be changed at run time (`R1:20`, `B:0` …). With the current budgets the model
above gives **≈ 3.7 Hz per sensor (est.)**; the `stats` command measures the real rates on the car
(M2). Frame format and commands:
[`docs/software.md` § Serial protocol](docs/software.md#2-serial-protocol).

### 5.6 Wiring

**Pin assignments at a glance.** Panel A lists every ToF breakout with its Pico 2 XSHUT pin
(GPIO and physical pin) and its I²C address on the shared I²C1 bus. Panel B shows the two USB links
of the Pi 5 and the other Pico signals (BNO085 UART-RVC, TCS34725 and its LED). Panel C shows the
three-wire DYNAMIXEL bus.

<p align="center"><img src="schemes/wiring_pin_assignments.png" width="900" alt="Wiring and pin assignments"></p>

**Wiring views, wire by wire.** The same connections drawn at pin level: (A) Pico 2 to the six
ToF sensors, the BNO085 and the TCS34725, with one colour per XSHUT line; (B) U2D2 to the two
XL330s in a daisy chain, pin 1 GND, 2 VDD, 3 DATA; (C) the Pi 5 USB ports to the U2D2 and the
Pico 2. Dashed lines are supply connections we still have to confirm on the car (H5, H8).

<p align="center"><img src="schemes/wiring_views.png" width="900" alt="Wiring views"></p>

The pin-by-pin list of every used Pico pin is also in
[`schemes/pico_wiring_pinout.png`](schemes/pico_wiring_pinout.png).

| Link | From → to | Physical layer |
|---|---|---|
| Sensor stream | Pico 2 → Pi 5 (`/dev/ttyACM0`) | USB CDC, labelled frames, 20 Hz |
| Motor bus | Pi 5 → U2D2 (`/dev/ttyUSB0`) → XL330 ID 1, ID 2 | USB → TTL, Protocol 2.0, 57,600 bps |
| Camera | camera → Pi 5 | CSI ribbon |
| User interface | Sense HAT → Pi 5 | 40-pin header |
| Power | battery → 2 × buck → Pi 5 rail / motor rail | see §5.2 |

All diagrams are also available as SVG in [`schemes/`](schemes).

### 5.7 Calibration methods

| What | How | Value in code | Re-done when |
|---|---|---|---|
| Steering centre | goal position with straight wheels, checked with `steer_45_test.py` (±45° swing around it) | `DXL_STEER_CENTER_POS = 2016` | the linkage is rebuilt |
| Steering gain | AI steering × 0.85, primitives × 1.1, tuned on the car | `AI_RUN_ANGLE_OFFSET`, `ANGLE_OFFSET` | after a new model |
| Camera | exposure, ISO, shutter and white-balance gains **locked**, identical for recording and racing | ISO 100, 15 ms, AWB (1.2, 1.5) | never during a season, because the dataset depends on it |
| Heading zero | `reset` to the Pico at the start line; `# OK reset` must be acknowledged within 1 s | `PICO_RESET_ACK_TIMEOUT_SEC = 1.0` | every run |
| Heading scale | asymmetric scale for CW / CCW, tuned on the car | 1.00 / 1.01 | after an IMU remount |
| Heading offset | wall-angle re-calibration (§6.5): median of ≥ 8 frames, rejected if σ > 6° | `calibrate_gyro_from_side_wall` | at run time |
| ToF noise | timing budget 40 ms, σ ≤ 45 mm, minimum signal rate, valid range status only | `vl53l4cd_patch.py` | new sensor type |
| Pillar colours | median HSV of the strong colour pixels in 53 red / 86 green standard-pillar photos | red (178, 228, 152), green (75, 196, 83) | new venue lighting |
| Pillar heights | RBF-SVM on 365 labelled pillars (§6.8) | `pillar_models.json` | new camera mount or tilt |
| Parking board | blue/red ratio of 46 red pillars vs. 133 board observations | `parking_board` in the model | new board material |

### 5.8 Noise, interference and failure handling

| Failure point | Effect if unhandled | Mitigation in our design |
|---|---|---|
| ToF optical cross-talk | wrong distances from a neighbour's pulse | strict round-robin: only one emitter on at a time |
| ToF dropout / out of range (`-1`, `-2`) | controller sees 0 or 999 cm | parser maps both to `-1`; controllers hold the last correction up to 0.5 s; EMA α = 0.5 |
| ToF spike (pillar, parking element) | full-lock steering | ToF only shifts the heading target, clamped to ±22° (§6.4) |
| IMU frame missing (`degree=nan`) | stale or wrong heading | angle held, `angle_valid=False`; frames before the reset ACK are discarded |
| Heading drift over 3 laps | parking turns off by degrees | wall-angle re-calibration with median and spread check; old offset kept if it fails |
| Motor fault (overload, voltage) | car stops in the run | start-up check reads the Hardware Error register, reboots and reconfigures the servo |
| Motor-rail brown-out | Pi reboot | separate buck converters for the Pi and the motors (§5.2) |
| Serial packet interleaving | corrupted commands | one I/O thread owns both serial ports |
| Lighting change | CNN and colour thresholds shift | locked exposure and white balance; palette from photos at our venue (re-calibrate on site) |
| Magenta board looks red | board repainted as a "green pillar" | board protection mask (§6.8), 0 / 126 wrong frames in replay |
| Script crash / Ctrl + C | motors keep running | `finally: car.shutdown()` stops both motors |

<p align="right"><a href="#top">↑ back to top</a></p>

## 6. Obstacle Management

### 6.1 Strategy

| Phase | Controller | Why |
|---|---|---|
| Direction detection | ToF L1 vs. R1 + operator confirmation | the inner wall is closer on the turning side |
| Unparking | gyro-held S-manoeuvre | the same in every run, so it does not need learning; starting in the lot is worth +7 points |
| Three laps | **CNN (behaviour cloning)** on (optionally colour-processed) frames | random walls and pillar layouts are hard to hand-code |
| Surprise pillar | **height-aware colour processing** before the CNN | turns the special pillar into a standard one (§6.8) |
| Lap counting | continuous heading, stop at ±(1080° − 25°) | does not depend on detecting floor lines |
| Drift removal | heading re-calibration against straight walls | errors accumulate over three laps (available, see §6.5) |
| Wall run + parking | cascade ToF/gyro control + scripted manoeuvre | needs centimetre precision; parallel parking is worth 15 points |

**Direction detection.** At the start the car averages the last five L1 and R1 readings. If the
right wall is closer, the course runs counter-clockwise; otherwise clockwise. The suggestion
appears on the Sense HAT LED matrix (pixel (0, 7) for CCW, pixel (7, 7) for CW). Holding the
joystick toggles the choice every second, and releasing it confirms and starts the run.

### 6.2 Open Challenge

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Detect: power on
    Detect: detect_run_clockwise<br>L1 vs R1 → CW / CCW
    Detect --> AILaps: joystick released
    AILaps: ai_run<br>CNN drives, ≤ 0.50 throttle
    AILaps --> Finish: abs(ψ) ≥ 1060°
    Finish: gyro_run<br>hold ψ = ±1080°, speed 0.4,<br>2.5 s or 2000 wheel-deg
    Finish --> [*]: stop in start section
```

The CNN drives until the heading has turned 1060°, just before the end of lap 3. A short
gyro-held straight at exactly ±1080° then brings the car to rest in the start section. The stop
does not depend on detecting a floor line. Models: `TransferFcwmypilot.h5` (CW) and
`PR_fccw.h5` (CCW, the newer model introduced on 2026-11-29, after the Nov 1 `data_pr_*` recordings).

### 6.3 Obstacle Challenge

Current entry point: [`AFI_CUP_ORun_V02.py`](src/pi5/competition/AFI_CUP_ORun_V02.py). Every
heading after the laps is written relative to `PARK_ANGLE = 1080`, so the whole parking sequence
can be shifted by editing one constant.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> Detect
    Detect: detect CW / CCW, load colour-trained model
    Detect --> Unpark
    Unpark: gyro_turn −45° → gyro_run → gyro_turn −30°<br>→ reverse at +4°, then at −20° (CCW values)
    Unpark --> AILaps
    AILaps: ai_run(color_swap=True), ≤ 0.35 throttle<br>until ψ = −(PARK_ANGLE − 25°)
    AILaps --> Approach
    Approach: reverse until B under 45 cm → forward<br>→ reverse-turn to −(PARK_ANGLE + 90°)
    Approach --> Square
    Square: reverse until B under 15 cm → forward<br>→ turn to −(PARK_ANGLE + 25°)
    Square --> WallRun
    WallRun: gyro_single_tof_wall_run<br>right wall, d* = 32 cm
    WallRun --> Park: parking element detected
    Park: forward until R2 under 15 cm → reverse-turn 78°<br>→ reverse until B under 6 cm → motor_run wiggle
    Park --> [*]
```

The CW program mirrors the CCW one: right becomes left, R2 becomes L2, and every steering
command and heading target changes sign. Mirroring the code, rather than tuning each direction
on its own, means one tuning pass covers both directions. Only the unparking was re-tuned
separately for CW in V02.

### 6.4 Wall following: cascade control

<p align="center"><img src="docs/assets/figures/control_cascade.png" width="900" alt="Cascade controller"></p>

The ToF sensors never steer the car directly; they only **move the heading target**. The gyro
loop, which updates far faster than the ToFs, does the steering. A noisy or missing ToF reading
can therefore only bend the target heading by a bounded amount. It cannot make the car swerve.

**Outer loop: wall distance → heading offset.** The trailing side ToF holds the wall distance
$d$ (R2 when driving forward along the right wall, R1 when reversing):

```math
\hat d_k = 0.5\,d_k + 0.5\,\hat d_{k-1},\qquad e_d = d^{\ast} - \hat d_k
```

```math
\Delta\psi = \mathrm{clip}\!\big(e_d\, g(|e_d|)\, s_\text{side}\, s_\text{motion},\ \pm 22^\circ\big),
\qquad
g(|e|) = \begin{cases}
0 & |e| \le 0.7\ \text{cm (deadband)}\\
1.5 \;/\; 0.8 & |e| < 2\ \text{cm}\\
2.5 \;/\; 1.0 & 2 \le |e| < 8\ \text{cm}\\
4.0 \;/\; 1.5 & |e| \ge 8\ \text{cm}
\end{cases}
\quad\text{(forward / reverse, °/cm)}
```

**Inner loop: heading → steering.**

```math
u = \mathrm{clip}\!\big(0.03\,(\psi_\text{ref} + \Delta\psi - \psi),\ \pm 1\big)\cdot \mathrm{sgn}(v)
```

The factor $\mathrm{sgn}(v)$ flips the steering when reversing, so the same law works in both
directions.

<table>
<tr>
<td width="55%"><img src="docs/assets/figures/wall_gain_schedule.png" alt="Gain schedule"></td>
<td>

**Why gain scheduling?** A single gain cannot handle both situations. With a high gain the car
oscillates around the target distance. With a low gain it takes too long to recover from a big
offset, for example after the 90° turn into the parking section. The scheduled gain reacts
strongly to large errors and gently near the target. Reverse uses lower gains: when reversing,
the steered front wheels are at the trailing end, so the heading responds more sharply to the
same steering command (rear-steer behaviour). All values were tuned on the car.

**Why PI for `gyro_run` in the Obstacle build?** On 2026-11-29 the straight `gyro_run`
segments of the parking approach were re-tuned from P-only ($k_p$ = 0.01) to
$k_p$ = 0.05, $k_i$ = 0.01. An integral term removes the steady-state heading error that a
P-only law leaves behind on a straight segment. The size of the effect follows from the
P law itself: a residual steering bias $b$ (for example a centre position a few counts off) leaves a
steady error $e = b/k_p$. For $b$ = 0.02 that is **2° with $k_p$ = 0.01, 0.4° with $k_p$ = 0.05 and
0° with the integral term** (est.; the logged before/after values are measurement M5). The Open
build keeps the P-only law.

</td>
</tr>
</table>

### 6.5 Heading re-calibration against a wall

After three laps the integrated heading has drifted. The car can stop parallel to a straight wall
whose true heading it knows (e.g. $-1080^\circ$) and measure its own angle to that wall with a
side ToF pair:

<table>
<tr>
<td width="50%"><img src="docs/assets/figures/wall_angle_geometry.png" alt="Wall angle geometry"></td>
<td>

```math
\theta_R = \mathrm{atan2}(R_2 - R_1,\ d),\qquad
\theta_L = \mathrm{atan2}(L_1 - L_2,\ d),\qquad d = 14.8\ \text{cm}
```

Both rays are perpendicular to the body, so $R_2 - R_1 = d\tan\theta$ holds at any distance from
the wall. For every new frame $i$ a candidate offset is computed:

```math
\psi_{\text{off},i} = \psi_\text{off} + \big(\psi_\text{wall} + \theta_i - \psi_i\big)
```

</td>
</tr>
</table>

**Robust acceptance.** Per side, at least 8 valid frames (2 to 80 cm) out of 20, collected within
2 s, are required. The new offset is the **median** of the candidates, and the side is rejected if
their spread exceeds 6°. If both sides pass, the one with more samples wins. If neither passes,
the old offset is kept, so a bad measurement can never make the heading worse.

**Current use.** In `AFI_CUP_ORun_V02.py` the two calls are present but commented out. The
parking approach now squares the car against the rear wall instead (reverse until B < 45 cm, then
B < 15 cm). Why V02 no longer needs them, reconstructed from the V01 → V02 code change:

1. **The wall does the job mechanically.** V01 needed an exact absolute heading before the parking
   turns. V02 measures every post-lap heading relative to `PARK_ANGLE` and then backs the car up to
   the rear wall, which squares it physically. A heading error left after three laps no longer
   reaches the parking manoeuvre.
2. **Time.** Each call stops the car for up to 2 s (`timeout = 2.0`), up to 4 s per round.
3. **Failure mode.** The calibration reads the side pair near the parking section, where the 20 cm
   parking element and pillars can stand next to the wall. A reading that hits the element is
   rejected by the 6° spread check, so the call then costs time and changes nothing.

The function stays in the library and is re-enabled by removing one `#`; M5 (§8.3) will show how
large the correction would be on the BNO085.

### 6.6 Parallel parking

The wall run ends when the **leading** side ToF sees the parking-lot element. That element stands
inside the corridor, so the leading sensor suddenly reads much less than the trailing one
(geometry in §5.4):

```math
\text{stop if}\quad \text{gate open}\ \wedge\ \big(d_\text{trailing} - d_\text{leading}\big) \ge 15\ \text{cm}
```

The **gate** opens only after the trailing sensor has read within $d^{\ast} \pm 5$ cm for **3
consecutive frames**, which proves the car is actually running along the wall. The frame that
triggers the stop is never fed into the distance controller, so the parking element cannot cause
a steering spike.

<details>
<summary><b>How the gate evolved (three iterations)</b></summary>

| Version | Gate condition | Problem found on the car |
|---|---|---|
| dual-ToF geometric | distance from $\tfrac{R_1+R_2}{2}\cos\theta$ within window | at large body angles the cos-correction compressed real 40–60 cm readings into the target window → false triggers |
| V04 (`gyro_wall_distance_run`) | reference ToF within ±5 cm **and** heading within ±5° | the wall controller itself turns the heading target away from the lane by up to ±22° to correct the wall distance (gain 2.5°/cm for a 2–8 cm error). Any wall error above 2 cm therefore puts the heading outside ±5°, the gate stays shut, and the car can pass the parking element without stopping |
| **V05 (current)** | reference ToF within ±5 cm for 3 consecutive frames | in use. The distance window alone already implies a small heading error, and the 3-frame rule replaces the heading check as the noise filter |

</details>

After detection the manoeuvre is a fixed, mirrored sequence: drive forward until R2 (CCW) reads
under 15 cm, so the car is level with the element; reverse-turn 78°; reverse until the back ToF
reads 6 cm; then three short open-loop moves (reverse with full steering, forward with opposite
steering, reverse again), each limited by the front/back ToF and by wheel distance.

### 6.7 AI pilot

<table>
<tr>
<td width="200" align="center"><img src="docs/assets/components/donkeycar_logo.png" width="180"><br><img src="docs/assets/components/tensorflow_logo.png" width="110"></td>
<td>

- **Model:** DonkeyCar `KerasLinear`, a CNN regressing *(steering, throttle)* from one RGB frame
- **Input:** 160 × 120 × 3, identical camera settings in training and racing
- **Loop:** `ai_run` at 15 Hz; measured loop rate and worst-case inference time logged every 5 s
- **Post-processing:** steering × 0.85; throttle × `max_speed` (0.35 Obstacle / 0.50 Open), an execution limiter that leaves the model output untouched
- **Models:** one per direction and challenge, see [§7](#7-training-pipeline)

</td>
</tr>
</table>

**Why separate CW and CCW models?** A single model would have to learn that the same image calls
for opposite behaviour depending on the course direction. Two specialised models avoid that
conflict, and the start-line direction detection selects the right one. The recorded data shows
the expected asymmetry: CW runs mostly steer right, CCW runs mostly steer left (§7).

<p align="center"><img src="docs/assets/figures/camera_views.jpg" width="880" alt="Camera views"></p>

### 6.8 Surprise Rule: height-aware pillar colour processing

**The task (rule version 2026-11-09).** After normal randomisation the judges replace one pillar
(never the first one in the driving direction) with a pillar of the **opposite colour**, 50 mm
or 150 mm tall instead of 100 mm. The car must pass it on the side of its **original** colour.
Each correct pass is worth +5 points (max +15); taking part is optional and declared before the
attempt.

**The problem.** Our CNN has learned "red → pass right, green → pass left" from 100 mm pillars.
It would pass the special pillar on the wrong side.

**Options we compared.**

| Option | Verdict |
|---|---|
| Re-record the whole dataset with special pillars and teach the CNN the height rule | rejected: the special pillar appears once per round, so the CNN would rarely see it; months of data at risk |
| Detect the special pillar and switch to a hand-coded avoidance manoeuvre | rejected: the manoeuvre would have to merge with the CNN's line at an unknown place in the section |
| **Repaint the special pillar in its original colour before the CNN sees the image** | **chosen**: the CNN keeps doing what it is good at; the new code is a pure image function that can be tested offline on photos |

```mermaid
flowchart LR
    A[camera RGB<br>320×240] --> B[mask magenta<br>parking board]
    B --> C[detect red and green<br>HSV seeds + bounded growth]
    C --> D[features per pillar<br>log area · aspect ratio<br>· bottom row for green]
    D --> E{RBF-SVM<br>low / standard / tall}
    E -- standard --> F[keep pixels]
    E -- margin below 0.15 --> F
    E -- low or tall --> G[repaint in the opposite<br>standard colour,<br>keep own shading]
    F --> H[resize 160×120]
    G --> H
    H --> I[KerasLinear CNN<br>steering, throttle]
```

<p align="center"><img src="docs/assets/figures/pillar_swap_examples.jpg" width="900" alt="Surprise Rule colour processing examples"></p>

**Why a learned classifier instead of one aspect-ratio threshold.** A 150 mm pillar far away and
a 100 mm pillar close by can have the same width-to-height ratio in the fisheye image, and a
pillar seen diagonally appears up to √2 wider. The plot shows that the classes separate only in
the **combination** of apparent size and shape. An RBF-SVM learns curved boundaries in that
plane, and its margin gives us an "I am not sure" zone where we leave the image unchanged.

<p align="center"><img src="docs/assets/figures/pillar_classifier.png" width="900" alt="Pillar height classifier"></p>

**Development iterations.**

| Date | Step | Result / reason for the next step |
|---|---|---|
| Nov 12 | idea: height from the pillar's bottom row vs. top row | aspect ratio alone is ambiguous (diagonal views ×1.41) |
| Nov 15 | 640 × 480 red-only prototype; then 238 photos at 320 × 240, both colours | three-class grouped CV: aspect only 85.0 % / 81.7 % → area + rotated aspect **100 % / 97.4 %** (red / green) |
| Nov 15 | per-frame decisions + 5-frame edge protection | clipped pillars at the image edge flipped decisions; protection holds a confirmed swap |
| Nov 22 | `ai_run(color_swap=True)`; 246 new captures, 23,677 frames recorded through the processor | training and racing images get the same transformation |
| Nov 27 | fused calibration on 365 targets; green adds the bottom-row feature with ±8 px jitter (camera pitch) | replay of 153 new targets: 132 → **137** correct actions; held-out last 28 %: 38 / 44 |
| Nov 29 | magenta parking-board protection | board wrongly repainted in **96 / 126 → 0 / 126** parking frames, **0** pillar decisions changed |

<p align="center"><img src="docs/assets/figures/parking_board_eval.png" width="880" alt="Parking board evaluation"></p>

**Known limitations (honest status).** All numbers above are offline replays of real camera
frames, not live runs. Green special pillars are the weak case: 55 / 64 swapped in replay, and 6
of 44 held-out frames were missed swaps, all green. In 59 of 129 replay frames something *off*
the board was still recoloured (mostly the orange floor lines, 42 frames). That does not change
the pillar decisions but adds noise to the CNN input. The next step is a live test on the mat,
then deciding before each round whether to take part, as the rules allow.

### 6.9 Edge cases

| Situation | Handling |
|---|---|
| Wrong CW/CCW guess at the start | operator sees the suggestion on the LED matrix and toggles it before release |
| Pillar clipped at the image edge | edge protection keeps a confirmed swap for a pillar that leaves sideways |
| Pillar first seen already clipped | no history → not forced; per-frame decision only |
| Red pillar next to the magenta board | board masked first; mixed scenes: 25 / 29 correct actions before and after the fix |
| Both colours in one frame | red and green detected from the original image separately, so a repainted pillar is never re-detected |
| Heading wraps past ±180° | Pico unwraps the yaw; the lap logic uses the continuous angle (±1080° = 3 laps) |
| ToF dropout in the wall run | last correction held ≤ 0.5 s, then the target heading only |
| Parking element seen too early (car not yet along the wall) | gate requires 3 frames within 32 ± 5 cm first |
| No `# OK reset` from the Pico | warning printed after 1 s; frames before the ACK are discarded |

<p align="right"><a href="#top">↑ back to top</a></p>

## 7. Training Pipeline

```mermaid
flowchart LR
    A[PS4 controller<br>human driver] --> B[Recording_N02.py /<br>recording_n03_color_swap.py]
    B --> C[(DonkeyCar tub<br>160×120 JPEG +<br>angle, throttle)]
    C --> D[clean tub<br>delete bad segments]
    D --> E[donkey train<br>KerasLinear]
    E --> F[.h5 model]
    F --> G[Recording --driving<br>bench test]
    G --> H[AFI_CUP_*Run*.py<br>competition]
    F -. transfer learning .-> E
```

1. **Record.** The recorders drive the car with a PS4 controller through the same DYNAMIXEL path
   as the competition code and write every frame with the operator's steering and throttle into a
   DonkeyCar tub. `recording_n03_color_swap.py` passes each frame through the pillar colour
   processor first, exactly as `ai_run(color_swap=True)` does when racing.
2. **Clean.** Unwanted segments are marked as deleted (DonkeyCar `deleted_indexes`). Deleted frames
   are excluded from training and from every statistic below.
3. **Train** with DonkeyCar's trainer: one model per challenge and direction. The Open models are
   fine-tuned from earlier weights (*transfer learning*).
4. **Deploy.** Copy the `.h5` files to the Pi and set `MODEL_PATH_CW/CCW` in the library.

<table>
<tr>
<td><img src="docs/assets/figures/dataset_composition.png" alt="Dataset composition"></td>
<td><img src="docs/assets/figures/dataset_sessions.png" alt="Recording sessions"></td>
</tr>
</table>

<p align="center"><img src="docs/assets/figures/dataset_command_distribution.png" width="820" alt="Command distributions"></p>

**What the data tells us.** About 88 % of the frames are Obstacle Challenge data, because that
challenge has far more visual variety (pillar colours and positions). The steering distributions
are mirror images between CW and CCW, which confirms that the two directions need separate models.
The throttle is almost always at full command, because the speed is limited at run time
(`max_speed`), not by the driver. The 23,677 frames of Nov 22 were recorded through the colour
processor, so the CNN also learns from repainted pillars.

**Competition models.** Each network is a ≈ 9.9 MB Keras `.h5` file (saved with Keras 2.15 /
TensorFlow 2.15, read from the file metadata). They are not stored in git; they are attached to the
release [`models-v3.2`](https://github.com/TopWRO/TopScholarEngineers_WRO-2026-documentation/releases/tag/models-v3.2).

| Challenge | Dir. | File | Download | Path on the car |
|---|---|---|---|---|
| Open | CW | `TransferFcwmypilot.h5` | [release asset](https://github.com/TopWRO/TopScholarEngineers_WRO-2026-documentation/releases/download/models-v3.2/TransferFcwmypilot.h5) (SHA-256 `30f6a592…3e1c3`) | `~/Top WRO FE 2026/Models/` |
| Open | CCW | `PR_fccw.h5` | upload pending (copy from the car) | `~/Top WRO FE 2026/Models/` |
| Obstacle | CW | `ocw_color_all.h5` | upload pending (copy from the car) | `~/PR_Models/` |
| Obstacle | CCW | `occw_color_all.h5` | upload pending (copy from the car) | `~/PR_Models/` |

The three pending files exist only on the car's Pi. They are added to the same release with
`gh release upload models-v3.2 PR_fccw.h5 ocw_color_all.h5 occw_color_all.h5`. The paths are set by
`MODEL_PATH_CW` / `MODEL_PATH_CCW` at the top of `AFI_CUP_V05.py` and `AFI_CUP_V05f.py`.

<p align="right"><a href="#top">↑ back to top</a></p>

## 8. Testing and Validation

**Test workflow.** Every change goes through the same four stages. Each stage needs less
hardware than the next, so a fault is caught as early and as cheaply as possible:

```mermaid
flowchart LR
    U[1 · offline unit tests<br>fake camera / motors<br>42 tests] --> R[2 · replay on real frames<br>calibration JSON reports]
    R --> B[3 · bench tools<br>wheels lifted]
    B --> T[4 · on-track runs<br>test log]
    T -- failure --> J[journal entry<br>+ fix] --> U
```

### 8.1 Offline, replay and bench results

| Stage | Tool | Result |
|---|---|---|
| Unit tests (no hardware) | `python -B -m unittest discover -s recording_color_swap/tests` | **42 / 42 pass in this repository** (2026-12-06; Python 3.9.6, NumPy 2.0.2, OpenCV 5.1.0, macOS). The reference implementation the tests compare against is included in `src/pi5/competition/Temp_test_01/` |
| Pillar classifier, grouped 5-fold × 3 seeds | `train_new_models.py` (dev repo) | red **100.0 %**, green **97.4 %** three-class |
| Pillar classifier, time split (first half → second half) | same | red **98.98 %**, green **97.86 %** |
| Colour processing, held-out last 28 % of the Nov 22 captures | `fusion_calibration_20261127.json` | **38 / 44** correct actions; 15 / 15 standard pillars kept |
| Parking-board protection replay | `parking_board_evaluation_20261129.json` | board repainted **0 / 126** frames (was 96); held-out 0 / 39 |
| DYNAMIXEL health and recovery | [`dxl_recover_test.py`](src/pi5/tools/dxl_recover_test.py) | used before every session |
| Steering range and centre | [`steer_45_test.py`](src/pi5/tools/steer_45_test.py) | centre 2016; wheel angle at ±1 ≈ 30–40° (est., §4.3) |

All rows above are offline or bench results. None of them is a track result; those are in §8.2.

### 8.2 Track tests: plan and per-run log

Every track run gets one row in [`docs/data/run_log.csv`](docs/data/run_log.csv), filled in right
after the run: date, challenge, direction, layout, program, model, colour swap on/off, laps, time,
parked, Surprise passes and the failure cause. The plan has 30 runs: 5 per direction for the Open
Challenge, 5 per direction for the Obstacle Challenge, and 5 per direction with a Surprise pillar
and `color_swap=True`. The layouts are drawn before the session, as the referees do.

**Pass criteria.** A run counts as a success when the car completes 3 laps inside the 3-minute limit
and, in the Obstacle Challenge, ends fully inside the parking lot. A Surprise pillar counts as
passed when the car passes it on the side of its **original** colour.

```bash
python3 tools/measure/run_log_summary.py     # prints this table from the CSV and draws a chart
```

| Challenge | Dir. | Colour swap | Runs done / planned | Success | Mean time | Parked | Surprise passes | Failure causes |
|---|---|---|---|---|---|---|---|---|
| Open | CW | off | 0 / 5 | - | - | - | - | - |
| Open | CCW | off | 0 / 5 | - | - | - | - | - |
| Obstacle | CW | off | 0 / 5 | - | - | - | - | - |
| Obstacle | CCW | off | 0 / 5 | - | - | - | - | - |
| Obstacle | CW | on | 0 / 5 | - | - | - | - | - |
| Obstacle | CCW | on | 0 / 5 | - | - | - | - | - |

**Status (2026-12-06).** The logged series has not been driven yet, so the table shows the plan and
no results. We do not fill in numbers we have not measured. The evidence of complete runs so far
is the two videos in §3: one Open run (video 1:06, recorded 2026-11-08) and one Obstacle run with
parking (practice run, video 2:45, recorded 2026-11-12, before the colour processing and ORun V02).

### 8.3 What colour processing costs on the Pi

The Surprise Rule stage runs on every camera frame, so its cost on the **Pi 5** decides whether it
can stay on. The AI loop targets 15 Hz, a budget of 66.7 ms per frame for camera read, colour
processing, CNN inference and motor commands together.

| Measurement | Workstation (measured) | Pi 5, `color_swap=False` (est.) | Pi 5, `color_swap=True` (est.) | Source on the car |
|---|---|---|---|---|
| AI loop rate | not applicable | 15 Hz (target held) | ≈ 12–13 Hz | `[ai_run PERF] actual=… Hz` |
| Work time per frame (avg / max) | not applicable | ≈ 25 ms / 40 ms | ≈ 80 ms / 100 ms | `[ai_run PERF] avg_work / max_work` |
| Colour processing per 320 × 240 frame | mean 18.9 ms, p95 27.2 ms (476 frames) | 0 (stage off) | ≈ 55 ms (18.9 ms × 3) | difference of the two work times |
| ToF refresh rate per sensor | not applicable | ≈ 3.7 Hz (timing model, §5.5) | ≈ 3.7 Hz (runs on the Pico) | Pico `stats` → `# STATS` |
| Heading correction per wall calibration | not applicable | ≈ 1–2° | ≈ 1–2° | `[gyro_wall_cal] OK … offset a° -> b°` |

**How the Pi values are estimated.** CNN inference of the 160 × 120 DonkeyCar model with Keras on
the Pi 5 CPU is about 20 ms, plus about 5 ms for the camera read and motor commands. The colour
stage is single-threaded image work; a Pi 5 core is roughly three times slower than the
workstation core used for the 18.9 ms, so we expect about 55 ms. ToF rates come from the
round-robin timing model and do not depend on the Pi. The heading correction assumes a drift of
about 0.5°/min for the BNO085's fused heading over a 3-minute round. **Consequence:** with the
colour stage on, the loop is expected to sit just above the 12 Hz threshold below, so the first
on-car measurement decides whether the stage can stay on for the whole run.

The workstation and the Pi values are kept in separate columns on purpose: a laptop CPU is several
times faster than the Pi 5, so the 18.9 ms must not be read as the Pi cost. One run with each setting
on the same layout gives all Pi values; [`tools/measure/parse_run_logs.py`](tools/measure/parse_run_logs.py)
extracts them from the saved console output (procedure in
[`open-items.md`](docs/open-items.md#measurements-car)). **Proposed decision rule:** if the Pi loop with
`color_swap=True` stays at or above 12 Hz, the stage stays on; below that, the CNN input is reduced
or the stage runs only in the sections where a Surprise pillar can stand.

<p align="right"><a href="#top">↑ back to top</a></p>

## 9. Systems Engineering: constraints, trade-offs and risks

**How the subsystems depend on each other.**

| If this changes… | …these must be re-checked | Example from this season |
|---|---|---|
| camera mount, tilt or lens | CNN dataset, colour palette, pillar height model | the pillar model is calibrated for this mount; a new tilt means new photos |
| gear ratio / wheel size | speed limits, `run_distance` values, wall-run gains | 1 : 3 chosen for the 35 % AI throttle (§4.2) |
| Pico firmware frame format | Pi parser, gyro sign, every heading target | Nov 1: labelled frames + sign fix; CW heading had never reached the stop angle |
| ToF positions | wall-angle formula (d = 14.8 cm), parking trigger margin | §5.4 |
| power wiring | brown-out behaviour of the Pi | motors on their own converter |
| processing time per frame | AI loop rate (15 Hz target) | colour processing must stay well under 66 ms per frame |

**Main constraints and the decisions they forced.**

| Constraint | Decision | Trade-off we accepted |
|---|---|---|
| Pi 5 CPU shared by camera, CNN and processing | CNN input 160 × 120; colour stage on 320 × 240 with NumPy/OpenCV only, no scikit-learn on the Pi (SVM exported as plain numbers) | lower image detail; SVM re-export after each calibration |
| Python is not real-time | sensor timing on the Pico; one I/O thread | 20 Hz sensor frames, ~3.7 Hz per ToF |
| XL330 torque | 1 : 3 gear-up | 3× less force (still 2× margin, §4.2) |
| 3-minute round | AI throttle 0.35 / 0.50 instead of slower, safer values | needs gyro/ToF primitives for precision parts |
| Surprise Rule announced Nov 9 | image pre-processing instead of retraining for the height rule | depends on pillar detection quality (§6.8 limitations) |
| ToF count vs. bus timing | 6 sensors round-robin | lower per-sensor rate; paired sides instead of more sensors |

**Risk register.**

| Risk | Likelihood | Impact | Mitigation | Status |
|---|---|---|---|---|
| Venue lighting differs from our lab | high | CNN and colour thresholds degrade | locked exposure; the capture and calibration scripts can re-measure the palette on site; option not to take part in the Surprise task | planned |
| Special green pillar missed | medium | −5 points and the round ends | margin-based "keep" zone; tall/low treated as one action; more green captures | open |
| Heading drift breaks parking | medium | parking points lost | wall re-calibration available; squaring against the rear wall in V02 | mitigated |
| Motor overload / fault | low | run stops | start-up error check + reboot; gear-up sized for < 35 % stall | mitigated |
| Pico protocol mismatch after a firmware change | was real (Oct 31) | no sensor data, gyro never zeroed | labelled frames, parser by field name, reset ACK | fixed Nov 1 |
| Parking element misread | low | stops early / late | 3-frame gate + 15 cm drop with 5 cm geometric margin | mitigated |
| Battery sag late in a session | medium | motor speed drops | velocity mode holds speed; converters regulate 5 V; voltage visible on the display | mitigated; runtime ≈ 2.8 h typical, ≈ 40 min worst case (est., §5.2) |

<p align="right"><a href="#top">↑ back to top</a></p>

## 10. Engineering Journal

<p align="center"><img src="docs/assets/figures/dev_timeline.png" width="860" alt="Development timeline"></p>

| When | Milestone |
|---|---|
| Jul 2025 | **US National Champions** with V1.0 (Pi 4, RC motor + servo, WT901 gyro) |
| Nov 2025 | **International Final, Singapore** with V2.0 (Pi 5 + Build HAT LEGO motors, Sense HAT IMU, 4 × VL53L0X) |
| Jul 29 – Aug 3 2026 | 203,732 training frames recorded |
| Aug 2026 | Chicago Affiliate Cup; switch to DYNAMIXEL XL330 documented (Aug 30) |
| Oct 11 – 25 2026 | Pico 2 sensor-hub firmware restructured in three iterations; DYNAMIXEL bench tools and recovery |
| Nov 1 2026 | Pi parser adapted to the labelled Pico frames; gyro sign fixed; Open data re-recorded |
| Nov 8 2026 | parking improvements; more Obstacle data |
| Nov 9 – 15 2026 | Surprise Rule announced; pillar-height classifier from 238 photos |
| Nov 22 – 29 2026 | colour processing in `ai_run`; fused calibration; `ORun_V02` with `PARK_ANGLE`; parking-board protection |
| Dec 8 – 10 2026 | **WRO International Final 2026, San Juan, Puerto Rico** |

The full decision log (problem → options → decision → evidence) is in
[`docs/engineering-journal.md`](docs/engineering-journal.md).

<p align="right"><a href="#top">↑ back to top</a></p>

## 11. Build and Reproduce

**Bill of materials**

| # | Part | Qty | Role |
|---|---|---|---|
| 1 | [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/) (8 GB) | 1 | main computer |
| 2 | [Raspberry Pi Pico 2](https://www.raspberrypi.com/products/raspberry-pi-pico-2/) | 1 | sensor hub |
| 3 | [ROBOTIS DYNAMIXEL XL330-M288-T](https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/) | 2 | drive (ID 1), steering (ID 2) |
| 4 | [ROBOTIS U2D2](https://emanual.robotis.com/docs/en/parts/interface/u2d2/) | 1 | USB ↔ TTL bus adapter |
| 5 | Adafruit VL53L4CX ToF breakout | 1 | front distance |
| 6 | Adafruit VL53L4CD ToF breakout | 5 | side and rear distances |
| 7 | BNO085 IMU breakout (UART-RVC) | 1 | heading |
| 8 | TCS34725 colour sensor with LED | 1 | floor colour |
| 9 | LoveRPi 5 MP camera module, 170° wide-angle lens (CSI) | 1 | vision |
| 10 | Raspberry Pi Sense HAT | 1 | joystick and LED user interface |
| 11 | Adjustable CC/CV buck converter with V/A display | 2 | 5 V rails |
| 12 | Molicel INR18650-P30B Li-ion cell (3.6 V, 2.85 Ah) + 3-cell holder | 3 | energy, 3S = 10.8 V, ≈ 31 Wh |
| 13 | DC barrel plug and lead (disconnect); 5 A fuse recommended | 1 | protection (est. from photos, §5.2) |
| 14 | LEGO Technic beams, pins, axles, gears, wheels | ≈ 200–300 (est.) | chassis, identified parts in [`models/parts-identified.csv`](models/parts-identified.csv) |

**Software setup**

```bash
# Raspberry Pi 5 (Raspberry Pi OS 64-bit)
python3 -m venv ~/env && source ~/env/bin/activate
pip install -r src/pi5/requirements.txt

# Pico 2: flash MicroPython for RP2350, then copy the hub firmware (flat, no folders)
mpremote cp src/pico2/*.py :
mpremote reset
python3 src/pi5/tools/pico_hub_test.py        # check the 20 Hz stream (no motors)

# Offline check of the Surprise Rule image path (no hardware, any computer)
cd src/pi5/competition
python3 -m venv /tmp/wro-test && source /tmp/wro-test/bin/activate
pip install "numpy==2.0.2" "opencv-python-headless==5.1.0.95"
python -B -m unittest discover -s recording_color_swap/tests      # expect: Ran 42 tests ... OK
```

**Run.** Place the car, start the script and confirm the direction on the Sense HAT joystick:

```bash
cd src/pi5/competition
python3 AFI_CUP_FRun.py        # Open Challenge       (motors move)
python3 AFI_CUP_ORun_V02.py    # Obstacle Challenge   (motors move)
```

> [!WARNING]
> Lift the wheels off the table before any test that moves the motors. The model paths at the top
> of `AFI_CUP_V05.py` / `AFI_CUP_V05f.py` must point to the downloaded `.h5` files.

**Versioning.** Software versions are listed in [`CHANGELOG.md`](CHANGELOG.md). The trained models of
v3.2 are attached to the release
[`models-v3.2`](https://github.com/TopWRO/TopScholarEngineers_WRO-2026-documentation/releases/tag/models-v3.2)
(table in §7).

<p align="right"><a href="#top">↑ back to top</a></p>

## 12. Repository Structure

```text
.
├── README.md            ← this document
├── CHANGELOG.md         versions and release notes
├── t-photos/            official team photo, member photos, team fun photo
├── v-photos/            six vehicle views + bottom
├── video/video.md       performance video links
├── schemes/             topology, power tree, pinout, sensor layout, parking geometry, control loop (PNG + SVG)
├── models/              chassis parts (LEGO Technic)
├── src/
│   ├── pi5/
│   │   ├── competition/             run scripts + core library
│   │   │   └── recording_color_swap/  Surprise Rule image stage + recorder N03 + tests
│   │   ├── data_collection/         Recording_N02 (PS4 → tub)
│   │   ├── manual_control/          RC driving with DYNAMIXEL fault monitoring
│   │   └── tools/                   bench tools
│   └── pico2/           Pico 2 MicroPython sensor-hub firmware
├── docs/
│   ├── software.md          threads, serial protocol, motion primitives
│   ├── engineering-journal.md
│   ├── photo-checklist.md   photos still to be taken
│   ├── open-items.md        measurements still missing
│   ├── data/                JSON behind every chart (dataset, git history, pillar model)
│   └── assets/              figures, photos, component images
├── tools/figures/       scripts that regenerate every figure (dark theme)
└── tools/measure/       parse_run_logs.py: car logs → measured ToF rates, AI timing, wall-cal corrections
```

Every figure can be rebuilt with `python3 tools/figures/make_all.py`
(see [`tools/figures/make_all.py`](tools/figures/make_all.py)).

<p align="right"><a href="#top">↑ back to top</a></p>

## 13. Lessons Learned and Next Steps

**Lessons**

1. **Let the learned and the deterministic parts each do what they are good at.** The CNN is good
   at varied scenes. Gyro and ToF control are better at anything that needs centimetres or degrees.
2. **Change the input, not the network.** For the Surprise Rule we transformed the image into one
   the CNN already understands, instead of teaching the CNN a rule it would rarely see.
3. **Bound the influence of every sensor.** The ToFs move a clamped heading target instead of
   steering directly. A bad reading costs a few degrees, not a crash.
4. **One owner per bus, one meaning per field.** The Oct 31 protocol mismatch silently stopped
   every frame from parsing. Labelled fields and a reset acknowledgement make such a mismatch
   loud instead of silent.
5. **Measure before trusting.** Every classifier change was replayed on real frames before it
   reached the car, and the replay reports are part of this repository.

**Next steps**

- Live tests of the colour processing on the mat; measure the processing time on the Pi.
- More green special-pillar captures; mask the orange floor lines.
- Measure and publish the power budget, success rates and ToF refresh rates.
- Use the TCS34725 floor-colour stream as an independent lap and section counter.
- Merge the Open and Obstacle library variants into one file with a configuration switch.

<p align="right"><a href="#top">↑ back to top</a></p>

## 14. License and Acknowledgements

Released under the [MIT License](LICENSE).

- [DonkeyCar](https://www.donkeycar.com/) for the camera, tub and Keras pilot framework
- Adafruit's VL53L4CD CircuitPython driver (MIT) and the MicroPython `I2CDevice` port by
  blobbybilb & BvngeeCord (MIT), used in [`src/pico2/`](src/pico2)
- ROBOTIS [DYNAMIXEL SDK](https://github.com/ROBOTIS-GIT/DynamixelSDK)
- Product photos (background darkened for GitHub's dark page): Raspberry Pi Pico and Raspberry
  Pi 5 © Raspberry Pi Ltd; BNO085 breakout © Adafruit Industries; DYNAMIXEL XL330 and U2D2 ©
  ROBOTIS ([e-Manual](https://emanual.robotis.com)). All other photos were taken by our team.
- Repository structure inspired by previous WRO Future Engineers teams, notably
  [ejm22/WRO-FE-XX](https://github.com/ejm22/WRO-FE-XX) and
  [KMIDS-GFM](https://github.com/Chayanon-Ninyawee/KMIDS-GFM-Future-Engineer-2025)

<p align="right"><a href="#top">↑ back to top</a></p>
