## 2026-11-16

### Code changes

Inspired by [video](https://youtu.be/KBkqJZ9JPc8?t=698), I added parameter to cut the corners of connector.
It can be turned off, I didn't test it yet.

Unfortunately, OpenSCAD is heavily limited, compared to tool like build123d, which I would probably use
for all my future projects. Due to that, proper chamfering and filleting is really a lot of hustle to do.
Current implementation cut out *N* mms from each corner of the trapezoid, without any rounding. The parameter
can be found at `default.conf.yaml->connector_dims->cut_off_corners_mm`. It ain't much but it honest work!

`cut_off_corners_mm` set to None or <0:
![Image no cut corners](./images/cut_off_corners_null.png)

`cut_off_corners_mm` set to 1:
![Image cut off corners 1mm](./images/cut_off_corners_1.png)

`cut_off_corners_mm` set to 2:
![Image cut off corners 3mm](./images/cut_off_corners_3.png)


### Hardware progress

Also, I've successfully built first prototype, using NRF52840 cheap, chinese nice nano clone, and built software
for it, using ZMK. I've only got this microcontroller on my hand, but the final version I would love to build
using arduino pro micro or RPi Pico and QMK Firmware, due to lack of the support for MIDI signals in ZMK.

![Keyboard front view](./images/front_view.jpeg)
![Keyboard back view](./images/back_view.jpeg)
![Keyboard side view](./images/side_view.jpeg)

I've got really valueable informations thanks to this prototype, next (I hope final 🙏) version have to be a
bit taller, to accomodate space for goldpin connectors.


## 2026-11-17

Today, I tested how [printfins](https://printfins.com/) could be used for this project
as a support structure. Manually, using webpage and setting up placement to `Full Coverage`
I've got really good results, with one small error - one support fin which doesn't support
any part of the model (right down corner of the image below).

![Fins support at partial octave model](./images/fins-support.png)

I've tested the CLI version, it is served as node module, and do the same model as
the webpage one. It could be successfully used as a part of building model pipeline.

Command:
```bash
node support-fins.mjs build/partial_octave.stl --mode full
```

### TODO

- [ ] Print one model using fins rather than classical supports
- [X] Report bug to the author

## 2026-11-22

I've added parameter to control number of segments, for round objects, thanks to [stack overflow post](https://stackoverflow.com/questions/54073851/how-to-set-special-variables-fa-fs-fn-in-solidpython).


Before:

![Before segments stand hole](./images/before-segments.png)


After:

![After segments stand hole](./images/after-segments.png)

Slicer shows the same time to build part, no matter how many segments do we use. Generator runs
a bit longer, for some models even 150% of previous time, but I think it's worth
the effort.


## 2026-11-23

Added configurable teardrop shape for screw holes.

Teardrop off:

![Teardrop screw hole off](./images/teardrop_off.png)

Teardrop on:

![Teardrop screw hole on](./images/teardrop_on.png)

It should be beneficial for screwing backplate using screw directly to the hole.
Probably it should be turned off for heat inserts. Found at [Maker's Muse video](https://youtu.be/KBkqJZ9JPc8?t=589).


## 2026-11-28

### OpenSCAD to build123d conversion

Refactored generator script to use build123d library in place of openSCAD. Thanks to scad123d, now it's possible to save models as STEP. Also whole process is way faster, and now segments configuration argument is obsolete and removed from the config.

### Full model preview

Added python interactive script with preview of the full model, using ocp-vscode:

![Full model preview](./images/full_preview.png)


### Bug found

Found and fixed bug with controller case height:

![Controller case bug](./images/controller-case-bug.png)

### Controller port new shape

Now controller port can be printed without any supports:

![Controller port new shape](./images/controller-port-new-shape.png)

## 2026-11-29

Written [website](https://mx-midi-kb-generator.streamlit.app/).


## 2026-11-30

Found error, preview not working with multiple of 24 except 12. Error happens when exactly keys and backplates preview is turned on. When separators preview is selected, there is no error.

![preview bug](./images/full-preview-bug.png)

- [x] Fix it

# 2026-12-23

TODOs:
- [ ] Add images and results of printing high version
- [ ] Changes at stand design
  - [ ] Add built-in support integrated with the wall
    - [ ] empty inside to work with cables
    - supported, more solid walls
    - less amount of wasted filament
  - [ ] stand on key height, with smaller max radius
    - Can work for one key module
    - probably easier to implement previous task in this setting
- [ ] Test with different total wall width
  - [ ] rename currently used argument
- [x] iteration at src/tmkb/primitives/base_builders.py:164 can be optimized

# 2026-12-24

TODOs:
- [x] Try to return self from builders, probably it could lead to smaller boilerplate
  - Tested, didn't like the results - too much hustle for really small code quality upgrade

# 2025-12-26

TODOs:
- [ ] Add port input shape as a internal of stand builtin support
- [x] validate teardrop vs stand total radius
  - In situation with both teardrop set true and total radius close to the screw radius it could happen that hole will be incomplete


Found bug with screw radius close to total stand radius with teardrop turned on:

![teardrop radius bug](./images/teardrop_radius_close_to_total_bug.png)

Reproduced with config:
```yaml
stand_r_mm: 1
stand_screw_r_mm: 0.9
teardrop_holes: true
```

# 2026-01-01

Added validation for teardrop radius bug.
