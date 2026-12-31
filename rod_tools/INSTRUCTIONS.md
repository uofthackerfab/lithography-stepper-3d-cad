# Making the ball joint rods

Six brass rods, 72.0 mm long, with a cone and a ball seat on each end. These steps replace the [Stepwise guide](https://www.stepwisedocs.com/docs/projects/open-micro-manipulator-13/guides/precision-ball-joints-rods-manufacturing-process-73) for the tools in this folder. All six rods must have the same ball-to-ball distance. The exact distance matters less.

**Status, Dec 31 2026: the fit gauge has been printed. A 2 mm rod would not enter the 2.15 hole and slides with some friction in 2.20, so the rod holes are now 2.20. The sharpener and press have not been used yet.** Correct this page as you go. For a normal batch after setup, use the short [user guide](USER_GUIDE.md).

Make 8 to 12 rods. Some get used for setting up, and some will go wrong.

## Parts and tools

| Printed part | Qty | Plate |
|---|---|---|
| `jig_A_72p8`, `jig_B_72p0` | 1 each | 1 |
| `fit_gauge` | 1 | 1 |
| `collet_bore_2p05`, `2p10`, `2p15` | 2 each, for testing | 1 |
| `sharpener_body`, `sharpener_cap`, `sharpener_clamp` | 1 each | 2 |
| `sharpener_shim_0.2`, `0.5`, `0.8` | 1 each | 2 |
| `press_head_x2` | 2 | 2 |
| `press_tray`, `press_lid` | 1 each | 2 |

| Bought item | Qty | Note |
|---|---|---|
| Brass rod, 2 mm | 1 m | Solid. For pipe, see the end of this page |
| Steel ball, 1 mm | 2 for the press, 12 for the stage | |
| M3x10 screw | 10 | 5 in the sharpener, 5 in the press. With only 5, take the sharpener apart first |
| M2.5x10 screw | 1 | Stop pad of the press |
| 18 mm snap-off knife blade | 1 | |
| Rubber bands | 2 | Around the jigs |

Tools: 2 mm drill bit, drill with reverse, flush cutters, pliers, wet sandpaper (about 400 and 800 grit) on glass or a flat tile, caliper, grease, paper, and a vise or bar clamp that opens at least 102 mm. Use hard M3 screws behind the balls (class 8.8, or black 12.9).

Wear eye protection when you cut rod, snap the blade and use the vise.

## A. Print and check the fits

### Step 1. Print

- Open the two files in `plates/`. They hold the settings: P1S, 0.2 mm nozzle, 0.10 mm layers, PETG, 3 to 5 mm brim, no raft, no supports.
- Print the parts in the orientation of the file.
- Keep the door open or the lid off. The bed is warm enough to soften PETG in a closed printer.
- Leave hole and contour compensation at 0. The allowances are already in the CAD.
- Remove the brim. Scrape any lip off the bottom edges.

### Step 2. Find your hole size

- Push a rod through the seven holes of the fit gauge. The numbers are hundredths over 2 mm: `15` means 2.15.
- Find the smallest hole that the rod slides through under its own weight.
- The tools are built for `20`, where the rod slides with some friction. If yours is smaller, the tools also work but are a little looser.
- If it is `25` or more, run the 2 mm drill bit through the holes by hand. If a rod still sticks, rebuild with that size (see the README).
- Jigs printed before Dec 31 2026 have 2.15 holes. Open them with the 2 mm drill bit, or print them again.
- The blade slots show which slot width your blade enters. The sharpener takes blades of 0.4 to 0.6 mm.

### Step 3. Clean the rod holes

- Turn the 2 mm drill bit by hand through each jig hole and through the sharpener bore.
- In the jigs, stop when the bit touches the floor. Do not drill the floor: it sets the rod length.
- Shake the dust out through the windows at the bottom.

## B. Cut the rods to length

### Step 4. Cut six rods in jig A

![Jig A with six rods](img/jig_load.png)

- Use jig A, the one with one bar on its top face.
- Push the rod into a hole from the top. It goes through the top guide, along the open trough, and into the middle and bottom guides. The funnels lead it in.
- Look through the window at the bottom. The rod end must touch the floor.
- Cut the rod about 0.5 mm above the top face. Do not cut it flush, because the cutters crush the end.
- Do the same for the other five holes.

![Section through a jig](img/jig_section.png)

The rod is held along its full length, so its end cannot leave the bottom guide sideways.

### Step 5. Put on the rubber bands

- Wind one rubber band around the jig above the middle guide, and one below it.
- The bands press all six rods into their troughs. This stops them sliding when you turn the jig over.
- Push each rod down once more, so that it touches the floor.
- Turn the jig over. If a rod drops, use a tighter band.

### Step 6. Sand the first end

![Sanding](img/jig_sand.png)

- Put the wet sandpaper on glass or a flat tile.
- Put the jig on it with the top face down. Hold it low, near the paper, so that it does not tip.
- Move in circles. Turn the jig a quarter turn now and then.
- Stop when all six ends are flush with the plastic and have an even finish.
- Look at the shallow ring in the top face. It is 0.2 mm deep. If it is gone, the face is worn and the jig must be printed again.

### Step 7. Sand the other end in jig B

- Take the rods out. If a burr holds a rod, push it out from the bottom window side with a thin tool, or file the burr.
- Clean the dust out of jig B, the one with two bars. Dust under a rod makes it short.
- Put the rods in with the finished end down and the rough end up.
- Check the windows, put on the bands and turn the jig over.
- Sand until all six ends are flush. About 0.8 mm comes off each rod, so start with the coarser paper.
- Do all six rods in the same run, so that any wear of the jig is the same for all.

### Step 8. Check the length

- Stand the six rods on a flat surface and lay a straight edge across the tops. It must not rock.
- They should be 72.0 mm long. A difference of up to 0.15 mm between rods is acceptable at this stage.
- Both ends must be flat, with no burrs.
- Repeat for the spare rods.

## C. Build the sharpener

### Step 9. Prepare the blade

![Blade](img/blade.png)

- Snap one segment off the knife blade with pliers.
- Dull the old sharp edge on sandpaper, just until it is safe. Keep it straight, because this edge locates the blade in the tool.
- Sharpen the opposite edge on 800 grit paper or a stone. Hold the blade at 60° and sharpen one side only.
- Measure between the two edges. The tool is made for 17.7 mm. For each 0.1 mm less, the flat on the rod gets 0.24 mm larger. Step 14 corrects this.

### Step 10. Fit the cap and the stop screw

- Screw the cap onto the body with two M3x10 screws. Line up its left and back faces with the body.
- Sand the end of a third M3x10 flat if it has a burr.
- Put the 0.5 shim (two notches) under its head. Drive it into the tall boss of the cap until the head is tight on the shim.
- The tip now stands 0.4 mm below the cap. This is the default depth stop.

### Step 11. Fit the blade

![Blade in its seat](img/sharpener_blade.png)

- Lay the blade on the body with its flat side against the plastic and the sharpened bevel toward you.
- The new edge points toward the rod bore.
- Push the blade up until its corner touches the cap. Then push it right until the old edge lies along the sloped wall.
- It must touch both, and lie flat. The cutting angle, 32° to the rod, is then correct. There is nothing to set by eye.

### Step 12. Clamp the blade

![Finished sharpener](img/sharpener_done.png)

- Hold the blade in place. Put the clamp over it, with the step at the bottom.
- Tighten the two M3x10 screws evenly.
- Look again: no gap at the cap, and no gap at the sloped wall.

![Section at the tip](img/sharpener_section.png)

## D. Sharpen the rods

### Step 13. Sharpen a scrap rod

- Put a scrap rod in the drill like a drill bit. Set the drill to **reverse** (counterclockwise). In forward the blade does not cut.
- Hold the sharpener in your hand or lightly in a vise. Put the rod in at the bottom.
- Turn slowly and feed gently. You should see whole curls of brass.
- Continue until the rod end meets the stop screw and the cutting stops.
- Brush the chips out.

If you see dust and no curls, the blade is dull or the drill turns the wrong way. If the edge chatters, tighten the clamp.

### Step 14. Trim the flat to 1.0 mm

![Rod ends](img/targets.png)

Measure the flat on the end. The first one can be 0.3 mm off. Change one thing at a time and use a new scrap end for each test.

| Flat is | Do this | Effect |
|---|---|---|
| Too large | Turn the stop screw out 1/4 turn | 0.16 mm smaller |
| Too large | Use the 0.8 shim (three notches) | 0.37 mm smaller |
| Much too large | Put a paper strip (0.1 mm) between the old edge and the sloped wall | 0.24 mm smaller |
| Too small | Use the 0.2 shim (one notch) | 0.37 mm larger |

Do not turn the stop screw out more than 3/4 turn. If in doubt, leave the flat a little large. A small flat has no room for the ball seat.

### Step 15. Sharpen both ends of every rod

- Sharpen both ends of all the rods without changing the setting.
- Clean the tool after each end.
- Check each flat. Put rods with a flat under 0.9 mm aside for setting up the press.

## E. Build the press

### Step 16. Prepare the two heads

![Press parts](img/press_exploded.png)

- File the tips of two hard M3x10 screws flat and square. These screws push on the balls.
- Drive one into the upper hole of each head, until its screw head is tight on the plastic.
- In one head only, drive a third M3x10 into the lower hole from the outside. Stop when its tip is about 3 mm out of the inner face. This is the stop screw, and this is head B.

### Step 17. Assemble the tray

- Drive the M2.5x10 screw into the end of the tray's middle block, until its head is tight. This is the steel stop pad.
- Put head A in the tray against the plain end of the block.
- Put head B in the other end, so that the stop screw faces the stop pad.
- Both heads must slide freely. If one sticks, scrape the sides of the tray.
- Fit the lid with two M3x10 screws. The screw in the round hole is the pivot. Loosen the screw in the slot by one turn, and the lid swings open.

### Step 18. Load the balls and a rod

![Ball and rod in head A](img/press_head.png)

- Clean the V grooves with a brush.
- Put a little grease on the short raised land next to each screw tip. Set a 1 mm ball in it, touching the screw. The grease holds the ball.
- Lay the rod in the long groove. Slide both heads in until the balls touch the rod.
- Close the lid and tighten the slot screw. Always close the lid: a free rod bends before the seat forms.

### Step 19. Bed in the screws

![Press in the vise](img/press_vise.png)

- Put the press in the vise. The jaws must touch only the two outer screw heads.
- Load a scrap rod. Close the vise until the stop screw meets the pad, then open it.
- Do this two or three times, and turn the rod over each time. The balls make small dents in the screw tips and then stop moving.

## F. Press the seats

### Step 20. Set the stop

![Section at the stop](img/press_stop.png)

- Load a second scrap rod with a fresh end on each side.
- Hold a strip of paper between the stop screw and the pad.
- Close the vise lightly, only until the balls, rod and screws touch.
- Turn the stop screw until it just grips the paper. A screwdriver reaches it through the hole in the outer end of head B.
- Turn the stop screw 3/4 turn counterclockwise. This allows 0.25 mm of pressing and about 0.13 mm of springback.

### Step 21. Press a test rod

- Close the vise slowly until the paper is gripped firmly at the stop. Then stop. Do not lean on the vise: over about 500 N the plastic behind the pad starts to give.
- Take the rod out and look at both ends. Each needs a round, centred seat about 0.66 mm across.
- Seat too small: turn the stop screw 1/8 turn counterclockwise. Seat too large: 1/8 turn clockwise. One 1/8 turn is 0.06 mm.
- Repeat with a new scrap rod until both seats are good.
- Do not touch the stop screw after this. It sets the same length for every rod.

### Step 22. Press all the rods

- For each rod: clean the grooves, check both balls, load the rod, close the lid, and press until the paper is gripped the same way.
- Do all rods in one session, with the same two balls.
- Replace a ball if it is flat or scratched. Then press one scrap rod before you continue.

### Step 23. Compare and choose six

- Clean the grease off the rods.
- Look at each seat with a magnifier. Reject seats that are off centre, oval or cracked.
- Put a ball on each end and measure across both balls with a caliper. Compare the rods with each other. Choose the six that agree best.
- A caliper that reads 0.1 mm finds only large errors. Use one that reads 0.01 mm if you can borrow it.

## G. Choose the collet

### Step 24. Test the rubber band collets

- Push each test collet onto a finished rod. The bore size is marked by small nicks in one side: none is 2.05, one is 2.10, two is 2.15.
- Choose the size that goes on by hand and does not slide when you pull it with the cord.
- Put a cord in its slot. It must snap in and stay.
- Print 12 of that size, two for each rod.

## If the rod is pipe

The project's GitHub parts list names brass pipe, 2 mm outside and 1 mm inside. The Stepwise list names rod. For pipe:

- Stop sharpening when a ring about 1.3 mm across is left. A 1.0 mm tip would leave a knife edge.
- The ball sits on the inner rim and needs less force. Start with the stop screw 1/4 turn out, not 3/4.
- These two numbers are estimates.
