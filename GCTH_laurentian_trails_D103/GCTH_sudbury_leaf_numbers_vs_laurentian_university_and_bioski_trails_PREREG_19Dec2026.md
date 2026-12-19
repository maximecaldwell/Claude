# PREREG: Sudbury leaf numbers against the Laurentian University campus trails and the BioSki ski trails · 19 Dec 2026

Max's ask (19 Dec, after the LLCA result): "now run it against the Laurentian University campus and BioSki trails".
This is the part the LLCA run (D103) listed as not covered. Label D104 (provisional). Written before any length,
coordinate or trail list of these trails was read.

## Already seen (disclosure)
- From D103: the OSM download of the box is on disk. Seen from it: that 129 trail-type ways exist, a count of
  their names (T-Bar Track, Loach's Path, Mochi's Path, Ptarmigans Trail, Jim Gordon Boardwalk, "85"), that 10
  ways carry piste tags, and the City layer's names and lengths (Loach's - University Connector 1.291 km, Link to
  University 0.716 / 0.528 / 0.004 / 0.000 km, printed BioSki "17 km ski + 5 km snowshoe").
- Seen in this pass: only that conservationsudbury.ca, laurentiannordic.com and nordic-pulse.com answer.

## Strings
As D103: EN, FR, SUM, DIFF, signed DIFF, and the steps inside EN and FR. Same null (20,000 random strings of
the same shape; SUM and DIFF built from random pairs).

## Material (to be frozen in raw2/)
- N1 OSM (the D103 download, base 19 Dec 2026): every path, footway, track, steps, cycleway, bridleway and every
  piste way in the box that is NOT within 60 m of the 13 LLCA trails already tested; split into (a) inside the
  OSM Laurentian University polygon or within 150 m of it, (b) piste ways, (c) the rest.
- N2 City layer routes named for the university (Loach's - University Connector, Link to University).
- N3 Any published list of the ski trails with names and lengths (Laurentian Nordic, Nordic Pulse, Conservation
  Sudbury BioSki page or map). Used as printed; if only a picture exists, it is read by eye and marked so.
- N4 Any campus trail map or list Laurentian University publishes, same rule.

## Tests (the D103 tests, same code where it applies)
A value hits; B in-order runs (trail lists in published order, legs along each trail); C nine-part objects with
lengths and decimals; D distance along each trail from each end and from each trailhead that a source names;
E nine successive legs; F coordinates (the digit and degree-minute-second reads of D103 scored against these
trails only, within 30 m); G names (zipped reads D1, D2, Z1, Z2 where in range; value = nth letter; value = nth
trail) and numbers in tags, trail numbers and marker numbers if a source gives any.
Network: these trails only, same build as the repaired D103 build (cluster 15 m, end-snap 35 m), frozen before
scoring. The network numbers are reported; no repair after scores are seen unless a control fails.

## Controls and bar
Same four planted controls. Bar: p < 0.001 AND it names something a person can walk to. The D103 looks count in
the same family: the two runs together are judged as one fishing pass.

## Limits stated now
Desk only. Laurentian University is private land: flag only, no visit planned from this. Ski trails are winter
routes; summer ground may differ.
