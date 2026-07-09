# ArduPilot diff all

If you fly with ArduPilot (Copter, Plane, Rover, Sub, or a VTOL/QuadPlane build),
you already know the problem: someone on the forum asks for help, and the
answer is "post your full parameter file." That file has 1,000-2,000+ settings
in it, and almost all of them are still whatever the firmware ships with. The
handful of things you actually changed -- your PID tune, your frame type, your
failsafe settings -- are buried in there somewhere.

Betaflight and iNav solved this years ago with a command called `diff all`:
it prints out *only* the settings you've changed. This is that, for ArduPilot.

**[Open the tool](https://ishaanpilar.github.io/ardupilot-diff-all/)** --
no install, nothing to sign up for. Drop in your parameter file, pick your
vehicle type, and you'll get a short list of just what's different from
stock, ready to copy and paste into a forum post.

## How to use it

1. In Mission Planner (or QGroundControl), save your full parameter list to
   a file -- this is usually called something like "Save to file" in the
   parameter list screen, and it produces a `.param` file.
2. Go to the tool linked above and drop that file in.
3. Pick your vehicle type if it isn't already picked for you.
4. You'll get a short table of only the settings that differ from default,
   plus a "Download CSV" button if you want to save or share it.

Nothing you drop in is uploaded anywhere -- it's all read and compared
right there in your browser.

## How accurate are the "defaults" it compares against?

They come from a real ArduPilot firmware build, so they should be close to
what your flight controller shipped with. That said, a few settings can
legitimately differ by board or airframe type, so treat this as a very good
starting point for figuring out what you've changed -- not a perfect,
guaranteed-exact match for your specific hardware.

## For advanced users: comparing your own flight log directly

If you have a dataflash log (a `.bin` file, e.g. `00000001.BIN` from your
flight controller's SD card) rather than a saved parameter file, there's also
a command-line tool that can compare against the exact defaults baked into
*your* specific firmware build -- no approximation involved. See
[`apdiff/`](apdiff/) for that.

## License

MIT -- see [LICENSE](LICENSE). Do whatever you want with it.
