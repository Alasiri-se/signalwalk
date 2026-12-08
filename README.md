# SignalWalk

**See where your Wi‑Fi actually reaches in your home.**

SignalWalk turns your Windows laptop into a Wi‑Fi signal meter. Put your floor plan on the
screen, walk through your home with the laptop, and SignalWalk paints the real signal
strength onto your rooms. You see at a glance which rooms are fine, where the dead zones
are, and which walls are blocking the signal.

![Platform: Windows 10/11](https://img.shields.io/badge/platform-Windows%2010%2F11-0078D4)
![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776AB)
![No packages to install](https://img.shields.io/badge/dependencies-none-2ea44f)
![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)

![SignalWalk showing a Wi-Fi heatmap of an example home: strong blue near the router, red in the bathroom behind a thick wall](docs/screenshot-map.png)

*The built-in example home with sample readings. Blue is a strong signal and red is weak.
The big dots are single measurements, and the line of small dots is a walk through the
hallway. On the left, SignalWalk sums it up: 83% of the home has good‑enough Wi‑Fi, and the
bathroom is the weakest spot because of the thick wall.*

## Contents

- [Why use it](#why-use-it)
- [How it works](#how-it-works)
- [What you need](#what-you-need)
- [Install and start](#install-and-start)
- [How to use it](#how-to-use-it)
- [Reading the map](#reading-the-map)
- [Tips for good measurements](#tips-for-good-measurements)
- [Saving your map](#saving-your-map)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Privacy](#privacy)
- [Limitations](#limitations)
- [For developers](#for-developers)
- [License](#license)

## Why use it

The Wi‑Fi icon on your phone or laptop only tells you how good the signal is **where you
are standing right now**. It doesn't show you the whole home. SignalWalk does, so you can:

- **Find the dead zones** before spending money on a mesh system or an extender.
- **Find a better spot for your router.** Drag the router on the map and see how the
  estimate changes, then move the real router and measure again to check.
- **Decide where a mesh point or extender should go**: somewhere between the router and
  the weak area, where the signal is still good.
- **Understand why** a room is weak. SignalWalk counts the walls between the router and
  each spot, and tells you when a thick wall or plain distance is the cause.
- **Check whether a change helped** by measuring before and after.

## How it works

```mermaid
flowchart LR
    A["Wi-Fi adapter<br/>in your laptop"] -->|"netsh wlan show interfaces"| B["server.py<br/>small helper on 127.0.0.1"]
    B -->|"signal reading, about once a second"| C["index.html<br/>in your browser"]
    D["You click where<br/>you are standing"] --> C
    C --> E["Heatmap on<br/>your floor plan"]
```

1. Windows knows how strong your laptop's Wi‑Fi signal is. A small Python helper
   (`server.py`) asks Windows for it with the built-in `netsh` command, about once a second.
2. The app runs in your browser. It shows the floor plan and the live signal.
3. You tell the app where you are by clicking that spot on the map. It saves the reading
   there.
4. Between your readings, the app estimates the signal from the router's position and the
   walls, and it learns from your readings to make that estimate fit your home. Places you
   measured show real values; places in between are an estimate, and the app always tells
   you which is which.

Everything stays on your computer. Nothing is uploaded, and no account is needed.

## What you need

- **A Windows 10 or 11 laptop with Wi‑Fi**, connected to the network you want to map.
  (It has to be a laptop: you carry it around while you measure.)
- **Python 3.8 or newer.** Only the standard library is used; there's nothing else to install.
- **A web browser:** Edge, Chrome or Firefox.
- **A floor plan, if you have one:** a screenshot, a photo of a paper plan or a picture
  from your landlord or estate agent. No plan? You can draw the walls yourself in the app.

## Install and start

1. **Download SignalWalk.** On this page, click the green **Code** button, then
   **Download ZIP**. (Or, if you use git: `git clone https://github.com/Alasiri-se/signalwalk.git`)
2. **Unzip it.** Right-click the downloaded ZIP, choose **Extract All…**, and open the
   extracted `signalwalk` folder.
3. **Install Python** if you don't have it: get it from
   [python.org/downloads](https://www.python.org/downloads/) or the Microsoft Store. If the
   installer shows a box called **Add python.exe to PATH**, tick it. To check, open
   PowerShell and type `python --version`; it should print a version number.
4. **Start SignalWalk.** Double-click **`Start SignalWalk.bat`**. If Windows asks whether
   to run it, choose **Run** (or **More info → Run anyway**). A black window opens. Keep it
   open while you use the app, because that's the helper reading your Wi‑Fi. Your browser
   opens SignalWalk at `http://127.0.0.1:8765/`.
5. **Look at the top-right corner.** It should show your current signal, for example
   `−47 dBm · Excellent here`. If it says something else, see
   [Troubleshooting](#troubleshooting).

To stop SignalWalk, close the black window.

Prefer the command line? From the `signalwalk` folder:

```powershell
python server.py
```

Options: `--port 8780` uses another port, and `--no-browser` doesn't open the browser.
Your map is saved per address, so keep using the same port.

## How to use it

The left side of the app walks you through the same steps.

### 1. Add your floor plan

Click **Upload floor plan**, paste a screenshot with **Ctrl+V**, or drag a picture onto
the page. A window opens to prepare the picture:

![The floor plan window: a phone photo of a paper plan has been cleaned up to white paper with dark lines, with a blue box around the drawing](docs/screenshot-plan-editor.png)

- **Drag a box** around your home. Only the part inside the box is kept, so leave out
  addresses, logos and phone screen bars. SignalWalk places the box around the drawing for
  you, so often you can keep it as it is.
- **Rotate** the picture if needed.
- Keep **Clean up** on. It turns grey paper, shadows and dark-mode screenshots into white
  paper with dark lines, so the signal colours show clearly behind it.
- Click **Use this plan**.

| You have | What to do |
|---|---|
| A screenshot or photo (JPG, PNG, WebP) | Upload, paste or drop it. |
| A PDF | Open it, take a screenshot of the plan (Windows: **Win+Shift+S**), then press **Ctrl+V** in SignalWalk. |
| An iPhone photo (HEIC) | Most browsers on Windows can't open HEIC. Take a screenshot of it, or send the photo to yourself as JPG. |
| A very large picture | It's scaled down automatically. Pictures over 40 MB are refused. |
| No floor plan | Skip the picture and draw the walls in step 3, or click **Use example** to try the app first. |

### 2. Set the scale

Pick **Scale** (key **S**) and drag along something with a known length: the plan's scale
bar or a wall you have measured. Then type its real length in meters. The app needs this
to know how far the signal travels.

### 3. Draw the walls that matter

Walls are what weaken Wi‑Fi indoors, so the estimate needs them. Trace them over your plan:

- **Thick wall** (key **T**): concrete, brick, bathroom tiles and outer walls. These block
  a lot of signal.
- **Wall** (key **W**): normal inside walls, such as plasterboard or wood.

Ends snap to other walls, and almost straight lines snap straight. You don't need every
wall; the ones between the router and the rest of the home matter most. Use
**Room name** (key **L**) to label the rooms, so the advice can name them.

### 4. Mark the router

Pick **Router** (key **R**) and click where your router stands. The map fills with a first
estimate right away. It's only a guess until you measure.

### 5. Walk around and measure

Carry the laptop around your home. There are two ways to record readings:

- **Walk & record** (key **K**), the fastest: click where you are, then walk slowly.
  Click again every time you stop or turn. Every reading along the way is saved on the line
  you walked. Press **Esc** or **Stop** when you're done.
- **Measure** (key **M**), the most precise: stand still, click your spot on the map, and
  hold still for about 4 seconds. The app averages 6 readings.

Cover every room, plus the places where Wi‑Fi feels slow and where you actually use it: the
desk, the sofa, the bed.

### 6. Read the result and try changes

- The panel **What the map says** shows how much of your home has good‑enough Wi‑Fi, the
  weakest area and why, and tips. For example, it tells you when your router sits in a
  corner and much of its signal goes out through the outer walls.
- Hover over the map to see the signal at any spot.
- Drag the router with **Select** (key **V**) to see how a new spot might change things.
  This is an estimate, so move the real router and measure again to be sure.

### Keyboard shortcuts

| Key | Tool | Key | Tool |
|---|---|---|---|
| **V** | Select and move | **K** | Walk & record |
| **W** | Wall | **L** | Room name |
| **T** | Thick wall | **S** | Scale |
| **R** | Router | **E** | Delete things |
| **M** | Measure | **Ctrl+Z** | Undo |
| **Delete** | Remove the selected item | **Esc** | Stop walking or measuring |

## Reading the map

The buttons above the map switch between three views:

| View | Shows |
|---|---|
| **Best estimate** | Your readings, plus the estimate filling the gaps between them. |
| **Measured only** | Only what you measured. Places far from your readings stay uncoloured. Nothing is guessed. |
| **Router only** | The estimate from the router and walls alone, ignoring your readings. |

A label on the map always says which one you're looking at. The colours follow signal
strength in dBm, where a number closer to 0 is stronger:

| Signal (dBm) | Colour label | What it means in practice |
|---|---|---|
| −50 and above | Excellent | Great for everything. |
| −50 to −60 | Good | Fast and reliable. |
| −60 to −67 | OK | Fine for browsing and video calls. |
| −67 to −75 | Weak | Slow; video may freeze. |
| below −75 | Dead zone | Drops out or barely works. |

## Tips for good measurements

- **Walk slowly.** Windows updates the reading about once a second.
- **Hold the laptop the way you normally use it**, at desk or lap height, not above your head.
- **Leave doors as they usually are.** Doors and people change the signal a little.
- **Expect small jumps.** Readings naturally vary by a few dB. For important spots, use
  **Measure**, which averages several readings.
- **Measure one network at a time.** If your router has separate 2.4 GHz and 5 GHz
  networks, map them separately. SignalWalk warns you if your readings come from different
  networks or access points.

## Saving your map

- Your map saves itself in your browser, for the address `http://127.0.0.1:8765/`. Use the
  same browser and port next time and it's still there.
- **Settings and saving → Save to file** downloads your map (floor plan, walls,
  measurements) as a `.json` file. **Open file** loads it again. Use this for backups, for
  another computer, or to keep one map per floor.
- **Open your own map automatically:** save your map to a file, rename it `my-home.json` and
  put it in the `signalwalk` folder. It opens on first start, and the **Load my home**
  button reloads it.
- In **Settings and saving** you can also change the map width and how much signal thin and
  thick walls block (5 dB and 14 dB by default). You can also remove the floor plan picture,
  delete all measurements or start over.

## Troubleshooting

| Problem | What to do |
|---|---|
| The black window closes right away, or says Python was not found | Install Python (see [Install and start](#install-and-start)) and tick **Add python.exe to PATH** if the installer offers it. If typing `python` opens the Microsoft Store, Python isn't installed yet. |
| "Port 8765 is used by another program" | Another copy of SignalWalk (or another program) is already running. Close the other black window, or start with `python server.py --port 8780`. |
| Top-right says **Helper not running** | The page was opened without the helper. Start the app with `Start SignalWalk.bat` and keep the black window open. |
| "Windows blocks Wi‑Fi details until Location is allowed" | Newer versions of Windows only share Wi‑Fi details with apps that may use your location. Open **Settings → Privacy & security → Location**, turn on **Location services** and **Let desktop apps access your location**. SignalWalk doesn't use your location; Windows just groups Wi‑Fi details under that setting. |
| "Wi‑Fi is not connected" | Connect the laptop to your Wi‑Fi network. A cable connection doesn't count. |
| **Measure** and **Walk & record** are greyed out | The app can't read the signal right now. The top-right corner says why. |
| My map is gone | You probably opened a different address or browser. Use the same port and browser as before, or load your saved file with **Open file**. |
| A PDF or HEIC picture won't open | See the table in [step 1](#1-add-your-floor-plan). |

## FAQ

**Can I use my phone instead of a laptop?**
No. Phone browsers aren't allowed to read Wi‑Fi signal strength. SignalWalk needs the
laptop's own reading from Windows.

**Does it work on macOS or Linux?**
Not yet. The helper only knows the Windows `netsh` command. Contributions are welcome (see
[For developers](#for-developers)).

**How accurate is it?**
Every dot on the map is a real reading from your laptop. Between the dots, the colours are
an estimate from a simple indoor model: the signal gets weaker with distance, and each wall
takes off a few dB. The model adjusts itself to your readings, and every reading corrects
the map around it. It's a good guide, not a radio simulation. Switch to **Measured only** to
see nothing but real data.

**Will my phone get the same signal?**
Roughly. Different devices have different antennas, so a phone in the same spot may differ
by a few dB. Weak and strong areas stay weak and strong.

**Does it need the internet?**
No. Everything runs on your computer, and the page is blocked from connecting anywhere
except the local helper.

**Can I map a home with several floors?**
Yes, one floor at a time: map a floor, **Save to file**, then **Start over** for the next
floor. Use **Open file** to switch between them.

## Privacy

- **Nothing leaves your computer.** The page can only talk to the local helper; its
  security policy blocks every other connection. The helper only answers requests from
  127.0.0.1 or localhost.
- **Your map** (floor plan, walls, measurements) is stored in your browser's local storage.
- **Your network name and your router's hardware address (BSSID) are not stored.** Saved
  maps keep only a scrambled fingerprint, made with a random key that never leaves your
  browser. That's enough to notice "these readings came from a different access point",
  but useless for finding where you live. Router addresses can be looked up in public
  location databases, which is why the real ones are never saved.
- **Saved map files still contain your floor plan.** Only share them if you're comfortable
  showing your home's layout.
- **Screenshots of the app show your network name** in the top-right corner. Hide it before
  sharing a screenshot.

## Limitations

- Windows only, because the signal is read through `netsh`.
- It measures the laptop's own reception (see the FAQ about phones).
- It can't know where you're standing; you show it by clicking on the map.
- One floor per map.
- The estimate between readings is a simple model. Furniture, mirrors, aquariums and
  neighbours' networks aren't part of it, but your measurements still capture their effect.

## For developers

There's no build step and there are no dependencies.

| File | What it does |
|---|---|
| `index.html` | The whole app: map, drawing tools, heatmap, floor plan window. Plain HTML, CSS and JavaScript, no libraries. |
| `server.py` | The local helper. It serves the page and reads the signal with `netsh`. Python standard library only. |
| `Start SignalWalk.bat` | Double-click starter for Windows. |
| `docs/` | Screenshots for this README. |

- **Run it:** `python server.py`, then edit `index.html` and refresh the browser. Restart
  the helper after changing `server.py`.
- **Helper API:** `GET /api/signal` returns JSON such as
  `{"ok": true, "rssi": -52, "pct": 96, "band": "5 GHz", "channel": "36", ...}`, or
  `{"ok": false, "error": "..."}` with a message for the user.
- **Security model:** the helper binds to 127.0.0.1 only, rejects other `Host` headers (DNS
  rebinding), serves an allow-list of files and sends a strict Content Security Policy.
  Imported map files are rebuilt field by field before use.
- **Adding files:** the `.gitignore` is an allow-list, so a user's map or floor plan can't
  be committed by accident. To add a new file to the project, add a `!/name` line for it.
- **Contributions are welcome,** for example reading the signal on macOS and Linux, or
  support for several floors.

## License

[MIT](LICENSE)
