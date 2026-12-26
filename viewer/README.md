# 3D viewer

The viewer is a web page. It shows the machine in 3D with the light rays from the projector to the chip and from the chip to the camera.
It needs only Python 3 and a browser.

![The viewer with the public model and the rays of two mirrors](../docs/img/tools/viewer.png)

## Start

1. Open a terminal in the repository folder.
2. Start a local web server:

   ```sh
   python3 -m http.server 8765
   ```

3. Open [localhost:8765/viewer/#public](http://localhost:8765/viewer/#public) in a browser.
4. Select **Optics only** to see the light path without the frame and the stage.
5. To stop, press Ctrl+C in the terminal.

## Controls

| Control | Function |
| --- | --- |
| Drag | Turn the model |
| Mouse wheel | Zoom |
| Right drag | Move the model |
| **Full machine**, **Optics only**, **Chip close-up** | Change the view |
| **Transparent parts** | Show the parts as glass, so that the rays inside are visible |
| **Rays** list and its check boxes | Select the ray set, and show or hide each light path |
| **Public model**, **Private model**, **Design B** | Change the model |

## Models

| Model | Address | File | In the repository |
| --- | --- | --- | --- |
| Public model: stage design A, simple projector shape | `/viewer/#public` | `assembly/public/stepper.glb` | Yes |
| Private model: stage design A, projector model of the manufacturer | `/viewer/` | `assembly/private/stepper.glb` | No. `cad.assembly` writes it if `vendor/projector.brep` is present. |
| Design B | `/viewer/#b` | `xyz_stage/step/design_b.glb` | No. The command below writes it. |

To make the model of design B (about 30 seconds):

```sh
uv run --with pyvista python -m xyz_stage.assembly --no-check --no-render
```

## If the page stays empty

- The page must come from the web server. It does not work if `viewer/index.html` is opened as a file.
- If the terminal shows "Address already in use", a server is already in operation: go to step 3. Or use a different number in step 2 and in the address.
- Without `#public` in the address, the page tries the private model first. Then select **Public model**.

## Files

| File | Content |
| --- | --- |
| `index.html` | The page |
| `rays.json` | The light rays. `uv run --with optiland --with pyvista python -m optics.rays` calculates them again. |
