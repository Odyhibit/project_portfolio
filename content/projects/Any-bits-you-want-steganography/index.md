---
title: 'Any Bits You Want Steganography'
date: 2026-12-19T15:59:06-06:00
draft: true
summary: "A browser-based steganography tool that hides any file inside a PNG, in whichever bits of whichever color channels you choose."
tags: [security, steganography, ctf, javascript, python]
tech: [JavaScript, HTML Canvas, Python, NumPy, Pillow, Tkinter]
repo: "https://github.com/Odyhibit/Any-bits-Steganography"
demo: "https://odyhibit.github.io/Any-bits-Steganography/"
cover:
  image: "web-version.png"
  alt: "The Any-bits Steganography web app: cover image and file pickers above a grid of bit checkboxes for the red, green, blue, and alpha channels"
  hiddenInList: false
---

**Try it:** the [web app](https://odyhibit.github.io/Any-bits-Steganography/)
runs entirely in your browser. Nothing is uploaded anywhere.

## The problem

Steganography hides data inside something that looks ordinary, such as a
picture. The classic technique is **least significant bit (LSB)** hiding:
every pixel has red, green, blue, and alpha values from 0 to 255, and changing
the lowest bit of each value shifts the color too little for anyone to notice.
Use those bits to store a message and the image still looks the same.

Most tools only do that one thing: the lowest bit, in a fixed set of channels.
In CTF challenges and puzzles, though, data turns up in all kinds of places,
like bit 5 of the red channel, or only the alpha channel. I wanted one tool
that could **hide or recover a whole file in any combination of bits** I chose.

## How it works

### Pick a cover, a file, and your bits

The app has three inputs: a cover PNG, the file to hide (any type), and a grid
of 32 checkboxes, one for each bit 7–0 of red, green, blue, and alpha. The
default is the classic setup, bit 0 of red, green, and blue.

As you change the selection, a **capacity indicator** updates live. It shows
how much the image can hold and what percentage your file plus its header will
use, or warns you if the file won't fit before you even try:

```
capacity (bytes) = width × height × (number of bits checked) ÷ 8
```

Both inputs accept drag and drop, and the cover preview switches to the stego
image once embedding finishes.

### A small file format

The hidden data isn't just the raw file. It starts with a small header, so
extraction can find the data and restore the file under its original name:

```
+---------+-------+--------------+------+------+--------+
| Content | STEGO | filename.txt | 0x00 | Size |  Data  |
+---------+-------+--------------+------+------+--------+
|  Size   |  5 B  |    varies    | 1 B  | 4 B  | varies |
+---------+-------+--------------+------+------+--------+
```

### Writing and reading the bits

Everything happens on an HTML canvas. The app draws the cover image, reads its
raw RGBA bytes with `getImageData`, and walks through pixels in order. Within
each pixel it goes channel by channel (R, G, B, A), and within each channel it
writes the selected bits from high to low:

```js
for (let px = 0; px < data.length; px += 4) {
  for (let c = 0; c < 4; c++) {
    bitmask[c].forEach(pos => {
      if (bitIdx >= binStr.length) return;
      const bit = parseInt(binStr[bitIdx]);
      const mask = 1 << pos;
      data[px + c] = (data[px + c] & ~mask) | (bit << pos);  // clear, then set
      bitIdx++;
    });
  }
  if (bitIdx >= binStr.length) break;
}
```

The modified pixels go back on the canvas and are exported as a PNG for you to
download.

Extraction runs the same loop in reverse to collect the bits, then **searches
for the `STEGO` signature**. If the signature isn't there, the bit selection
doesn't match how the file was hidden, and the app tells you so instead of
handing you garbage. If it finds the signature, it reads the filename up to the
null byte, then the 4-byte little-endian size, and offers exactly that many
bytes as a download with the original filename.

## How it got here

The tool started as a **Python desktop app**: Tkinter for the interface and
Pillow for the images, packaged as a Windows `.exe` with PyInstaller. The bit
selection and file format above come from that version.

![The original desktop app's settings tab](gui-settings.png)

The first Python version built the data as a string of `"0"` and `"1"`
characters and looped over pixel tuples. It worked, but it was slow on large
images, so I rewrote the core with NumPy arrays and integer bit operations.
Later I rebuilt the whole thing as a single static web page, so anyone can use
it without installing Python or downloading an executable. The web version
uses the same header format.

While working on this I also experimented with **matrix embedding**, a
technique based on Hamming codes that hides *k* message bits in 2<sup>k</sup> − 1
LSBs while changing at most one of them. That grew into its own project,
[Matrix Steganography](https://odyhibit.github.io/matrix_steganography/).

## What was hard

**Bits and bytes are easy to get backwards.** Several bugs came down to
ordering. One was a missing endianness argument when reading the 4-byte size.
Another was that hiding and extraction have to walk channels and bits in
exactly the same order, or the data comes out scrambled. Putting the `STEGO`
signature at the front made these bugs obvious right away, instead of showing
up as quietly corrupted output.

**Speed in Python.** Strings of `"0"` and `"1"` characters are easy to debug
but slow. Switching to NumPy arrays and bit masks made the desktop version
usable on large images.

**Telling the user what will fit.** The earlier versions only found out the
cover was too small partway through embedding. The web app works out capacity
up front, counting the header too, so you can change the image or bits before
you click anything.

**Only lossless output.** The result has to be a PNG. Any lossy format like
JPEG would destroy the hidden bits, so the app takes PNG input and always
exports PNG.

## Result and what I learned

The current version is a single-page web app with no build step and no
server. It hides and extracts files in any combination of bit planes, warns
about capacity, and supports drag and drop. The earlier Python desktop app is
still in the repo.

What I learned:

- **Bit manipulation and binary formats:** masks, endianness, and designing a
  small header that can be checked.
- **Image data in the browser:** using the canvas `getImageData` /
  `putImageData` / `toBlob` pipeline to edit raw pixels and save them without
  any server.
- **Moving a tool to where users are:** rewriting a desktop Python app as a
  static web page made it far easier for other people to use.
