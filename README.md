# Stencil Bridge Island Checker

Flag disconnected stencil islands in a small text grid and report the adjacency-dependent support count.

![Terminal capture from the bundled sample run](docs/demo.webp)

## Run

Use Python 3.11 or newer. The tools use only the Python standard library.

```sh
python app.py sample.txt
python app.py sample.txt --json
```

Use a rectangular text grid. A # cell is retained material, a . cell is a cutout, and + is a proposed bridge. A retained cell on any outside edge connects its component to the frame. Coordinates in the report are one-based.

The default uses shared edges as connections. Use --adjacency 8 to compare the effect of corner adjacency in the grid model. A physical stencil needs a bridge with real width. Use --include-bridges to count + cells as retained and compare the remaining islands.

Try python app.py sample.txt --include-bridges --adjacency 8 to see both changes on the sample.

Run `python check.py` to verify the bundled sample and edge cases.
