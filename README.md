# Claude Usage

A Cinnamon desklet for Linux Mint that shows your Claude Code usage limits: the 5-hour “Session” and 7-day “Weekly” windows, how much of each is used and when it resets. It supports several accounts, and it never reads your credentials or uses the network.

![Claude Usage desklet](claude-usage@Anegm-exe/screenshot.png)

Unofficial. Not affiliated with, endorsed by or sponsored by Anthropic. Claude is a trademark of Anthropic.

## Demo

[▶ Watch the demo video](docs/showcase-demo.mp4), a 3D tour of the desklet and its features.

## How it works

Claude Code runs a small bundled script, `bridge.py`, as its status line. The script saves only the two usage windows to a file in `~/.local/state/claude-usage@Anegm-exe/`, and the desklet reads that file. You add the script to Claude Code’s settings once, and the desklet shows you the exact entry to paste.

The numbers only update while Claude Code is running.

![Architecture: Claude Code runs the bridge, which writes one file per account that the desklet reads](docs/architecture.svg)

## Requirements

- Linux Mint 21 or newer with Cinnamon
- `python3`
- Claude Code, signed in with a Claude Pro, Max or Ultra subscription

## Install

Copy the desklet folder into Cinnamon’s desklets folder:

```bash
mkdir -p ~/.local/share/cinnamon/desklets
cp -r "claude-usage@Anegm-exe/files/claude-usage@Anegm-exe" ~/.local/share/cinnamon/desklets/
```

Then right-click the desktop, choose **Add desklets** and add **Claude Usage**. To connect it to Claude Code, follow [Setup](claude-usage@Anegm-exe/README.md#setup) in the desklet’s README. That README also covers several accounts, the settings and uninstalling.

## Try it without Claude Code

`dev/make_fixtures.py` writes fake usage data, so you can see every state of the desklet:

```bash
python3 dev/make_fixtures.py demo     # five accounts
python3 dev/make_fixtures.py clear    # remove the fake data
```

## Status

Version 0.9.x. The desklet has been tested with sample data. Testing against live data from a Claude subscription is still to come, and Claude Code has been reported to omit the usage limits in some versions.

## Behind the project

How the desklet evolved from a reference photo to 0.9.2, and the engineering behind it. Click the image to see it full size.

[![Version history of the desklet and its architecture, decisions, solved problems and testing](docs/information.png)](docs/information.png)

## License

[MIT](LICENSE)
