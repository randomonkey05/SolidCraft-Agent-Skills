# examples - the shelf of worked examples

One job: hold one folder per example, each showing a real build with the skills, its files and what it did and did not prove. Examples are evidence for the skills; skills never depend on them.

## Inputs
- Reference (every example): `../_templates/example/README.md`
- Reference (every example): `nema17-bracket-45/README.md` (a complete one to match)
- Working (this example): the design, export and image files from the session

Do NOT load: the other examples' binaries, the skills themselves (name them instead).

## Shape of an example

- Folder `examples/<kebab-slug>/` with a `README.md` whose first heading is `# Example: <what was built>`.
- Sections, in this order (leave one out only if it cannot apply): The brief, Files, Routing (skills loaded), How it was built, What it taught, What is and is not verified.
- Files next to the README: `.json` (SolidCraft design), `.3mf`, `.step` where useful; pictures in `images/`, drawings in `drawings/`, versions in `v1/`, `v2/`. Large reference files are gzipped.
- Rebuilds of someone else's tutorial or product say so in their README, and the source is recorded in NOTICE. No copyrighted drawings, videos or solution files.
- Every example is listed under "More examples" in the README with one line.
- Exception: `engineering-drawing-reference/` is a reference model moved out of `solidcraft-engineering-drawing` to keep its zip small, not a worked example. It needs only its README saying what the file is and which skill uses it.

## Check

`python scripts/links.py` passes, and a person opens the README on GitHub and confirms every image renders and every file in Files exists.
