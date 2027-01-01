# Rendering 3D on the person's computer

Only for the 3D videos. Drawn ones are rendered here and need none of this.

The previews are made here. The final pictures are made by Blender on his computer ("afik", Windows, GeForce RTX 3050, Blender 5.3), because his graphics card needs about 1 second a picture and this machine about 7. A second, hidden Blender does the work: whatever he has open stays untouched, and he can go on using the computer, only a game would stutter.

## 1. At the start of the job, before you research

Both of these need him, so find out early and go on working while he answers.

**Is Blender there?** Load the tools in one search, then:

```
ToolSearch  select:mcp__remote-devices__Blender__execute_blender_code,mcp__remote-devices__get_device_info,mcp__remote-devices__device_request_folder_access,mcp__remote-devices__device_commit_files,mcp__remote-devices__device_stage_files,mcp__remote-devices__computer_resolve_access,mcp__remote-devices__computer_request_access,mcp__remote-devices__computer_open_application,mcp__remote-devices__computer_release_lock
execute_blender_code   import bpy; result = {"blender": bpy.app.version_string}
```

"Cannot connect to Blender" means it is closed. Open it for him: `computer_resolve_access` with `["Blender 5.3"]` (another version: look it up with `computer_list_apps`), `computer_request_access` with what came back and a short reason in Hebrew, `computer_open_application`, about 10 seconds, `computer_release_lock`. He can approve that from the phone. The connection starts together with Blender.

**Is the folder connected?** `get_device_info` lists it under `connectedFolders`: `C:\Users\menah\Videos\Snackumentary`. If it is not there, call `device_request_folder_access` once, with a reason. The question may appear only on the computer itself, so from the phone he does not see it. No answer: tell him in one line what to do (open this chat in the Claude app on the computer, + next to the message box, "Add folder", that folder) and go on; look again when he says it is done. The folder is connected for one chat only, so every new chat asks once.

If the tools are missing or the computer does not answer, it is off or the Claude app is closed. Say so once and make a drawn video today; the next one is 3D. Only if he asked for 3D, prepare everything up to the package.

## 2. Render

```bash
python3 $S/short.py pack DIR            # or --pick hook-b
```

It prints the four calls with everything filled in; use them as they are:

1. `device_commit_files` puts the zip into `Videos\Snackumentary\_blender\`.
2. `execute_blender_code` unpacks it and starts the hidden Blender. It answers at once.
3. `execute_blender_code` with `status.json`: `state`, `done`, `total`, `seconds`. The first picture takes up to a minute, then it is about 1 second each. Wait with `sleep` in between, every 3 to 5 minutes, and use the time: title, sources, the next video. `failed` comes with the error; the full log is `log.txt` in the same folder.
4. `device_stage_files` brings the clips here, one per scene.
5. `short.py render DIR --from ...` adds captions, sound and music and runs the final checks.

Stopped halfway (computer asleep, Blender closed)? Repeat step 2: finished scenes are kept. After a change run `pack` again: only the changed scenes are in it.

Several videos: start them one after another, not at the same time.

## 3. Without the computer

`short.py render DIR --here` does everything in this machine: smaller pictures, 15 instead of 30 a second, close to an hour for a video of 30 seconds. Run it in the background, not in one foreground command. Good for one 3D video that he wants today; otherwise a drawn one is quicker and looks better than this small version.

A scheduled run usually has nobody there to approve anything: try the connection once, then make a drawn video.

## 4. What stays on his computer

`Videos\Snackumentary\_blender\` holds one folder per video with a `.blend` file for every scene. He can open those in Blender, look around and change things. The skill clears its own job folders after 21 days and touches nothing else. When he likes to have the finished videos on the computer too, put them into `Videos\Snackumentary\` with `device_commit_files`.
