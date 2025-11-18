**Subject:** Buffelgrass Annotation System Ready - Start Annotating While We Wait for GETI 🌱

Hi Kim, Stephen, and Kaitlyn,

Quick heads-up: I've set up a cloud annotation system so we can start building training data while we wait for the GETI platform to be ready. This lets us make progress now rather than sitting idle.

## What I've Set Up

I've created **1,034 training chips** (1024×1024 pixel image tiles) randomly selected from a pool of ~30,000 possible locations. These possible locations come from dividing each of Stephen's source aerial images into a 6×5 grid of non-overlapping tiles—so we're systematically sampling across the entire coverage area. The 1,034 chips we'll annotate are randomly selected from this grid to give us good spatial coverage without overwhelming anyone. Each of you has been assigned **5 groups** with **40-70 images each** (~250 images per person).

The system runs on a Google Cloud VM that I'll **shut down when we're not actively using it** to keep costs minimal—it only runs when we need it, and all your work is automatically saved.

## Your Login Details

**URL:** http://35.203.139.174:8080

**Your Credentials:**
- Kim: username `kim` / password `buffelgrass2088`
- Stephen: username `stephen` / password `buffelgrass2088`
- Kaitlyn: username `kaitlyn` / password `buffelgrass2088`

## Your Assigned Tasks

When you log in, you'll see 5 tasks assigned to you (named with your name). Click on any task, then click **"Open" → "Job #1"** to start annotating.

**Assignments:**
- **Kim:** Groups GX, IL, KG, LT, NI (274 images)
- **Stephen:** Groups PD, RA, RB, TR, VC (233 images)
- **Kaitlyn:** Groups VQ, VT, WK, XI, YO (260 images)

## How to Annotate in CVAT

**The Basics:**
1. **Click "Open" → "Job #1"** on your first task
2. You'll see an image with a toolbar on the left
3. **Draw polygons** around features by clicking points around their edges
4. **Close the polygon** by clicking the starting point or pressing N
5. **Label it** by selecting a class (see below)

**Three Classes to Label:**
- 🔴 **buffelgrass** - Our target invasive grass (what we're trying to map)
- 🟡 **other_grass** - Native grasses that look similar to buffelgrass
- ⚪ **background** - Everything else (you can skip labeling background or use it for practice)

**Shortcuts (make your life easier):**
- **N** - Start a new polygon shape
- **Right arrow** - Next image
- **Left arrow** - Previous image
- **Ctrl+Z** - Undo last point
- **F** - Finish current shape
- **Escape** - Cancel current shape

**Tips:**
- Don't worry about perfection—rough boundaries are fine for training
- If you're unsure about buffelgrass vs other_grass, make your best guess (we can always refine later)
- You can zoom in/out with the mouse wheel
- Save happens automatically as you work
- Take breaks! The work is tedious but valuable

**Progress Tracking:**
The system shows which images you've completed. Work at your own pace—there's no rush. Even 10-20 images annotated is helpful.

## Why This Matters

These annotations become the "ground truth" that teaches our AI model what buffelgrass looks like versus other vegetation. The more diverse examples we provide, the better the model performs across different lighting, seasons, and terrain.

This initial batch gives us enough data to train a first-pass model and see how well it works, which will inform our GETI setup later.

## Questions?

If you run into any issues or have questions about what you're seeing in the images, just let me know. I can also hop on a quick call to walk you through it if the written instructions aren't enough.

I'll keep the VM running for the next week so you can work on it whenever you have time. Just give me a heads-up if you need it turned on at a specific time.

Thanks for helping make this project happen!

Aaryn

---

**P.S.** If you want to see the bigger picture: each chip is one tile from a 6×5 grid within one of Stephen's aerial photographs covering southern Arizona. The bin codes (like "GX" or "PD") are random groupings used to distribute the work evenly across the entire coverage area—they don't correspond to specific geographic regions, which is intentional to ensure you all get a representative mix of terrain types.

