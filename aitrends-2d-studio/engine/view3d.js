// engine/view3d.js — the 3D part of a shot's camera, for the 3D casts (Marker Pop and humanlike).
// A 2D camera can push, pan, crane and roll the frame; with 3D characters it can also orbit around them and look up
// or down at them. Shots set these per frame; the player resets them before every shot.
//   orbit: radians the camera has swung around the characters (they turn by -orbit on screen)
//   pitch: radians of camera tilt; > 0 looks down at the characters (high angle), < 0 looks up (low angle)
export const view = { orbit: 0, pitch: 0 };
export const resetView = () => { view.orbit = 0; view.pitch = 0; };
