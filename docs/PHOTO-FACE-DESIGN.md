# Photo face design rules

Learned 2026-12-18 from Fabio's own Photos faces on an Apple Watch
Ultra 4 (iOS 26 / watchOS with the new Photos face controls).

## Time Size is the layout control

There is no Top/Bottom position switch. The options are:

| Time Size | Layout |
| --- | --- |
| Dynamic | Auto: size, position and tint chosen from the image itself |
| X-Large | Stacked, hour over minutes, down the left side |
| Large | Single line, big, at the top |
| Medium | Single line, top, image zooms in tighter |
| Small | Single line, small, top center |

## Dynamic can be nudged by the image

Dynamic reads the composition. Design for the layout you want:

- **Subject right + clean empty zone left** nudges Dynamic to
  stacked X-Large on the left (Fabio's Freddy bow-tie photo).
- **Clean sky / empty band on top** nudges it to a top layout
  (his Lisbon rooftops photo, lime time in the blue sky).
- **There is no bottom layout.** A later test series (PROCESS.md section 13) proved the single-line sizes all sit at the top; position is dynamic around the subject. A calm band belongs at the TOP.
  (his Freddy grin photo, time across the plain chest/fur).

Time color is sampled from the image. Pick the palette with the
time color in mind.

## Proportions

- Author artwork at the watch frame ratio: 410x502 points,
  export 820x1004 px (ratio 0.817).
- Phone-tall artwork (e.g. 1280x1664, ratio 0.77, or taller) gets
  re-cropped by the Watch app: subjects zoom, edges and details
  (a bow tie at the bottom) get cut, and the intended time zone
  moves. What you see in the preview must be what lands on the watch.
- Keep the subject and every important detail inside the frame,
  with nothing important touching the time zone.
- No text, numbers or logos baked into the artwork. The watch adds
  the time.

## Production flow (official path)

1. Save the artwork to the iPhone Photos app (long-press in Safari >
   Save Image lands it in Photos; a download to Files needs an extra
   Share > Save Image step).
2. Watch app > Photos face > Choose Photos > pick the artwork.
3. Set Time Size (or leave Dynamic if the image was designed to
   nudge it).
4. Add the face, then tap it > Share > **Mail** to yourself. Mail,
   unlike other share routes, includes both the `.watchface` file
   and its preview.
