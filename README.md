# Linefold

A small city, moving. An original subway design game.

![Linefold subway map](docs/screenshot.jpg)

**Districts:** Old Town, The Docks, Low Quarter, Union, The Heights, The Loop, and Elsewhere - a seventh that generates a new city from a seed every run and never runs out, with your best kept on the device.

**Live:** https://aeiouvcode.github.io/linefold/

## About

Six districts, each with a goal. Drag between stations to lay lines and move passengers between shapes; reach the district's target before a station overflows. The city grows every day, and at the end of each week you choose an upgrade: an extra carriage, a new train, a bigger interchange or more tunnels under the river. Finishing a district opens the next one; progress is kept on the device.

## Built with

Canvas 2D and Web Audio in one `index.html`. No dependencies.

## Run locally

```sh
git clone https://github.com/aeiouvcode/linefold.git
cd linefold
python3 -m http.server 8000
```

Then open http://localhost:8000.
