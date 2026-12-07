# Linked designs in a git repo

Part of `solidcraft-checking` (from the official 0.57.0 skill), read when an assembly of linked parts is kept in a repo.

An assembly of linked designs (`component.insert_design`) or linked STEP files (`file.insert_step`) keeps a copy of each part's bodies, which is most of its file and changes with every part: save it once with `file.save {linked_bodies: false}` and its file keeps the links only, reads the bodies from the part files when it opens, and stays that way on later saves. A link keeps its bodies in the file all the same when its file is missing, has changed since the design read it, or has no record of what it read (run Update Links, then save again; the save's `warnings` name each such link), and so does a STEP file inserted with `reader: "cadmpeg"`.
