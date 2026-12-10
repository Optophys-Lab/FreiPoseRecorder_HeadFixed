# FreiPoseRecorder_HeadFixed
Records synchronized video from multiple Basler cameras on the head-fixed rig, with frames triggered by an Arduino.
The GUI shows the camera streams, lets you adjust camera settings, and can be controlled remotely via TCP/IP
by the ReachingTask GUI (<https://github.com/LucaHabelt/ReachingTask>), together with
MCC_DAQ_HeadFixed (<https://github.com/Optophys-Lab/MCC_DAQ_HeadFixed>).

Adapted from FreiPose_Recorder by Artur Schneider (<https://github.com/Optophys-Lab/FreiPose_Recorder>),
based on RecordTool (<https://github.com/lmb-freiburg/RecordTool>).
Docs: <https://optophys-lab.github.io/FreiPoseRecorder_HeadFixed/>

## Installation
1. Install Basler **pylon**: <https://www.baslerweb.com/de/downloads/downloads-software/#type=pylonsoftware>
2. Create an environment and install (Python 3.8–3.10):

        conda create -n Recorder_env python=3.9 -y
        conda activate Recorder_env
        git clone https://github.com/Optophys-Lab/FreiPoseRecorder_HeadFixed.git
        cd FreiPoseRecorder_HeadFixed
        pip install -e .

## Run
Start the GUI from the **inner** `FreiPose_Recorder` folder (config files are loaded relative to it):

    conda activate Recorder_env
    cd <path>\FreiPoseRecorder_HeadFixed\FreiPose_Recorder
    python GUI_run.py

## Session workflow with ReachingTask
1. Trigger Arduino is plugged in and running `camfreq_v2`.
2. Start MCC_DAQ_HeadFixed and FreiPose. FreiPose automatically connects to the cameras, loads
   `default_settings.settings.json` and connects to the trigger Arduino.
3. Check the images with **RUN**, adjust exposure/gain if needed, then **STOP**.
4. Click **Enable REMOTE mode** in FreiPose and **ENTER REMOTE-mode** in MCC_DAQ.
5. Start the session in ReachingTask. It starts and stops DAQ + video recording and copies the videos to the session folder.
   FreiPose stays in remote mode between sessions.

## Configuration
### General (`FreiPose_Recorder/configs/params.py`)
Most important fields:
- `DEFAULT_COM_PORT` COM port of the trigger Arduino (**set per PC**, currently `COM11`)
- `HOST` / `PORT` remote control address (`127.0.0.1:8881`)
- `DEFAULT_SETTINGS_FILE` camera settings loaded on startup
- `AUTO_CONNECT_CAMS`, `AUTO_LOAD_SETTINGS`, `AUTO_CONNECT_COM` what to do automatically on startup
- `TRIGGER_LINE_IN` camera input line for the trigger (`Line1`)

### Camera names (`cameras.json`)
Cameras are registered by serial number on first connection. Edit the names here; settings files are matched to cameras
**by name**. Current rig: `sideview`, `topview`, `bottomview`, `facecam`.

### Camera settings (`*.settings.json`)
Saved and loaded with **SaveSettings** / **LoadSettings** (cameras must be connected).
- Per camera: `exp_time` (µs, must be shorter than the frame interval), `gain`, `color_mode`, `flipX`/`flipY`, `crf`
- Global: `save_path`, `HW_trigg` (should be `true`), `codec`, `crf` (higher = smaller files, lower quality)

**AutoExpose**, **AutoGain**, **WhiteBalance** and **Flip X/Y** act on the selected camera (or all, with **all cams**).
Save the settings afterwards to keep them.

## Hardware trigger
With **HW-triggered** on, every frame is started by a TTL pulse from the Arduino, so all cameras are in sync and
the MCC DAQ records when each frame was taken. The frame rate is set by the trigger frequency.

    FreiPose --serial--> Arduino Nano Every (pin D2) --> camera Line1 (all cameras)
                                                     \-> MCC DAQ channel 4 ("Camera_Trigger")

- **Sketch in use:** `camfreq_v2` (ReachingTask repo, `arduino/Camera_Trigger/camfreq_v2`). FreiPose sends `S<fps>` to start and `Q` to stop.
- On start, the trigger only begins once all cameras are ready; on stop, the trigger stops before the cameras.
  So the number of trigger pulses on the DAQ should match the number of video frames.
- **Do not press Ping while recording.** `camfreq_v2` treats it as "stop", so the trigger stops. It also never replies to a ping,
  so a grey Ping button is normal.
- `Arduino/CamTriggerFromFreiposeRemote` is a newer sketch with a 10 s watchdog. It is not usable yet, because FreiPose
  does not send keep-alive commands, so the trigger would stop after 10 s.

## Remote control
FreiPose listens on `HOST:PORT` for one client. Messages are JSON, one per line. Main message types:
`start_rec`, `start_viewing`, `start_calibrec`, `stop`, `status_poll`, `copy_files`, `purge_files`.
See `check_and_parse_messages` in `GUI_run.py` for the fields, and `RemoteFreiposeCamControl.py` for a minimal test client.

ReachingTask sends: `start_rec` (after starting the DAQ) → `stop` (before stopping the DAQ) → `copy_files` → `purge_files`.
Its FreiPose settings (`freipose_port`, `freipose_fps`, `freipose_local_save_dir`, …) are in
`python/config/reaching_task_settings.json` in the ReachingTask repo.

## Troubleshooting
- **Trigger does not start**: the Arduino connect button should show *Connected*. Otherwise check the COM port and
  close the Arduino IDE serial monitor.
- **Trigger stopped mid-recording**: Ping was pressed.
- **No frames with HW trigger**: check the Camera_Trigger trace in MCC_DAQ and the cable on `Line1`.
- **Settings not applied to a camera**: its name in `cameras.json` doesn't match the settings file.
