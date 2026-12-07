# Command scripts (solidcraft-cli)

Part of the `solidcraft-modeling` reference, from the official 0.57.0 skill. Read it when there is no MCP session and the commands run from a shell.

## Command scripts: the same commands from a shell

Without an MCP session, put the commands in a file and run it with `solidcraft-cli`. The file has a batch's shape, `{"commands":[{"command":ID,"params":{...}}]}`: the worked example in `worked-example.md` is a whole script.

```
solidcraft-cli eval plate.json                                  # build and measure, write nothing
solidcraft-cli run plate.json --out plate.step --save plate.sc  # build, then write the files
solidcraft-cli run --in plate.sc --param L=120 --out long.step  # the saved design at another value
solidcraft-cli commands --id solid.extrude                      # one command's parameters and schema
```

- **Check:** `eval` prints what `measure` returns. Compare `volume_mm3` and `faces` with your expected values before you write a file.
- **Export:** `--out FILE` exports after the last step, in the format of its extension (`.step`, `.stl`, `.3mf`, `.obj`); repeat it for several files. `--save FILE.sc` keeps the design with its parameters. The script needs no `file.export` step.
- **Failure:** a step that fails stops the run, names itself (`step 9 (solid.fillet): ...`) and writes nothing. Fix that step and run again.
- **Bodies:** a body is `Body1`, `Body2`, ... unless the feature that makes it gives `body_name`. A feature's `name` names the feature, not the body.
- **Other sizes:** change parameters on the saved design (`run --in plate.sc --param ...`). `--param` on the script itself replays every step with the new value, so a point written as coordinates (the fillet's `[40,25,3]`) no longer lies on its edge and the step fails.
- **Colour:** `appearance.assign {"bodies":["Body1"],"color":"#2f6fb4"}`. `pbr` is optional, needs `color` or `appearance`, and takes all three of `{"metallic":0,"roughness":0.5,"dielectric_ior":1.5}` or none.
- **Polylines:** `sketch.line {"points":[[0,0],[30,0],[30,10],[0,20]],"closed":true}` draws the whole outline in one step; `closed` joins the last point to the first.
