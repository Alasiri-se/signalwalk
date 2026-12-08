# SignalWalk

See where your Wi‑Fi actually reaches at home. Put your floor plan on the screen,
walk around with your laptop, and SignalWalk paints the real signal strength onto
your rooms, so you can see dead zones and where the signal leaks out.

- **Real measurements.** Your laptop's own Wi‑Fi reading, about once a second.
- **Walk & record.** Click where you are, walk, click again. Every reading along the way is placed on the map.
- **Fills the gaps.** Between your readings it estimates the signal from the router position and the walls (thin or thick), and it tells you which parts are measured and which are estimated.
- **Plain advice.** It shows how much of your home has good‑enough Wi‑Fi, where the weakest area is and why, and whether moving the router would help.
- **Private.** Everything runs on your computer. Nothing is uploaded.

## Requirements

- Windows 10 or 11 with Wi‑Fi (the signal comes from Windows' `netsh` command)
- [Python](https://www.python.org/downloads/) 3.8 or newer. No extra packages are needed.
- Any modern browser (Edge, Chrome, Firefox)

## Start

Double-click **`Start SignalWalk.bat`**. A small window opens (keep it open) and your
browser shows the app at `http://127.0.0.1:8765/`.

Or, from a terminal in this folder:

```
python server.py
```

Options: `--port 8780` to use another port, `--no-browser` to skip opening the browser.
Your map is saved in the browser for that address, so keep using the same port.

## How to map your home

1. **Add your floor plan.** Click *Upload floor plan*, paste a screenshot with **Ctrl+V**,
   or drop a picture on the page. Photos of a paper plan work too. In the next window:
   - drag a box around your home, leaving out addresses, logos and phone screen bars
     (only the part inside the box is kept)
   - rotate it if needed
   - keep *Clean up* on to turn grey paper and shadows into white paper with dark lines

   No plan? Draw the walls with the **Wall** and **Thick wall** tools, or try the example.
2. **Set the size.** Use the **Scale** tool: drag along the plan's scale bar or a wall
   you know, then type its real length in meters.
3. **Mark walls.** If you uploaded a picture, trace the walls that matter. Use **Thick wall**
   for concrete, brick, bathroom tiles and outer walls, and **Wall** for normal inside walls.
4. **Mark the router** with the **Router** tool.
5. **Measure.** Carry the laptop around:
   - **Walk & record:** click where you are, walk slowly, and click again wherever you stop or turn.
   - **Measure:** click where you stand and hold still for 4 seconds.

   Cover every room, plus the places where Wi‑Fi feels slow.

The map has three views: **Best estimate** (your readings plus the estimate between them),
**Measured only** (nothing guessed) and **Router only** (the estimate alone).

### Floor plan pictures

| You have | What to do |
|---|---|
| Photo or screenshot (JPG, PNG, WebP) | Upload, paste or drop it. |
| PDF | Open it, take a screenshot of the plan (Windows: **Win+Shift+S**), then press **Ctrl+V** in the app. |
| iPhone photo (HEIC) | Most browsers on Windows can't open HEIC. Take a screenshot of it, or send it as JPG. |
| Very large picture | It's scaled down automatically. Pictures over 40 MB are refused. |

Phone photos are turned the right way up automatically. In a photo of a paper plan, or a
screenshot of a page in a dark viewer, the box starts around the drawing on the page and
leaves out the table or viewer around it. Dark-mode screenshots (light lines on black) are
flipped to dark lines on white.

### Open your own map automatically

If a file named `my-home.json` sits next to `server.py`, it opens on first start, and the
*Load my home* button reloads it. Make one with *Settings → Save to file* and rename it.
`.gitignore` keeps it out of git, because it shows your home.

## How it works

`server.py` is a tiny web server that only answers your own computer (127.0.0.1). It
serves the page and, at `/api/signal`, the output of `netsh wlan show interfaces`:
signal in %, RSSI in dBm, band and channel.

The page (`index.html`, no libraries) draws the map. Between readings it uses a simple
indoor model: the signal drops with distance from the router (log‑distance path loss), and
each wall it passes through takes a few dB off (5 dB for thin walls, 14 dB for thick ones,
both changeable in Settings). The model is fitted to your readings, and each reading
corrects the map around it. This is a good estimate, not a radio simulation. Your
measurements are what count.

Signal strength colours (dBm, closer to 0 is stronger):

| dBm | Label | Meaning |
|---|---|---|
| −50 and above | Excellent | Great for everything |
| −50 to −60 | Good | Fast and reliable |
| −60 to −67 | OK | Fine for browsing and video calls |
| −67 to −75 | Weak | Slow, video may freeze |
| below −75 | Dead zone | Drops out or barely works |

## Privacy

- Nothing leaves your computer. The page can only talk to the local helper. Its security
  policy blocks all other connections, and the helper ignores requests that don't come
  from 127.0.0.1 or localhost.
- Your map (floor plan, walls, measurements) is stored in your browser's local storage.
- Your network name and your router's hardware address (BSSID) are **not** stored. Saved
  maps keep only a fingerprint made with a random key that never leaves your browser,
  enough to notice "these readings came from a different access point", but useless for
  finding where you live. (Router addresses can be looked up in public location databases,
  which is why the real ones are never saved.)
- Saved map files (*Save to file*) still contain your floor plan. Only share them if
  you're comfortable showing your home's layout.
- Before adding screenshots of the app to this project, check they don't show your network
  name (it's in the top-right corner of the app).

## Limitations

- Windows only, because it reads the signal through `netsh`.
- It measures the laptop's own reception. A phone in the same spot may differ by a few dB.
- Windows refreshes the reading about once a second, so walk slowly when recording.
- It can't know where you're standing. You show it by clicking on the map.

## License

[MIT](LICENSE)
