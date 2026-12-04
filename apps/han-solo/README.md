# Morse Code

Team app for `han-solo` in the FabLab Tildagon hackathon repository. It turns typed text into visible Morse code and lets you enter Morse code with the C button and read the decoded text on the badge display.

## Features

- Enter letters, numbers, and supported punctuation with the on-screen text editor.
- Play the message using the onboard LEDs and display. Dots are white circles and dashes are red bars; all LEDs use the same signal color.
- Adjust the dit duration from 50 ms to 2000 ms in 25 ms steps. The default is 150 ms, and each dash lasts three dits.
- Decode Morse by pressing and releasing C. A press shorter than two dits is a dot; a longer press is a dash. Letter and word spacing are inferred from pauses.
- Read decoded characters in a large scrolling line. Adjust its speed on the badge and retain the chosen speed in settings.

## Controls

### Main screen

- **E**: enter or edit a message.
- **B**: play the message.
- **C**: open Morse decode mode.
- **A / D**: increase or decrease dit duration by 25 ms.
- **F**: leave the app.

### Decode mode

- **C**: press and release to enter a dot or dash.
- **A / D**: increase or decrease the scrolling speed.
- **F**: return to the main screen.

## Install on a Tildagon

From the repository root, run:

```sh
make push APP=apps/han-solo
```

This copies the app into `/apps/han-solo/` on the badge and resets it. The app uses the built-in display, frontboard buttons, and LEDs; it does not require a Hexpansion or an external sensor.

## Attribution

100% vibe-coded using GPT-6.2 Sol (High).
