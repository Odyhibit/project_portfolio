---
title: 'QR Workbench: Step-by-Step Decoder'
date: 2026-12-19
draft: true
weight: 1
summary: "A QR code decoder that shows its work. It takes a photo of a QR code from pixels to message one visible step at a time, including Reed–Solomon error correction."
tags: [qr-codes, error-correction, teaching, javascript]
tech: [JavaScript, HTML Canvas, Reed–Solomon]
repo: "https://github.com/Odyhibit/QR_workbench"
demo: "https://odyhibit.github.io/QR_workbench/decoder.html"
cover:
  image: ""       # TODO: screenshot of the decoder, ideally the Error Correction tab with outlined error codewords
  alt: ""
  hiddenInList: false
---

**Try it:** the [decoder](https://odyhibit.github.io/QR_workbench/decoder.html)
runs in your browser. Load any QR code image and step through it.

*This is one half of QR Workbench. The other half is the
[encoder](../qr-workbench-encoder/).*

## The problem

A phone reads a QR code in a fraction of a second, and every library hides how
it does it: you put in an image and get back text. That's great if you just
want the text, but it doesn't help you learn how QR codes work. It also gives
up on a damaged or deliberately altered code without telling you why.

I wanted a decoder that **shows its work**. It should go step by step, from
pixels to message, with every intermediate result visible on screen, so you
can see what each part of the code is for. It should also let you step in and
supply information by hand when part of the code is too damaged to read
automatically.

## How it works

The decoder has four tabs. Each one follows a stage of the QR standard, going
from the physical layer (the modules) to the logical layer (the bits and bytes).

### 1. Load the image: find the grid

Upload a photo or screenshot. The decoder finds the quiet zone (the blank
border around the code) and measures the module size, then estimates the
version: QR codes come in 40 sizes, from 21×21 to 177×177 modules. You can
drag the four corner markers to line them up with a tilted or skewed code. The
decoder then computes a **perspective homography** from those corners and
samples the center of every module, so it can read photos taken at an angle,
not just perfect screenshots.

### 2. Mark the components: the physical layer

Before reading any data, you have to know which modules *aren't* data. Buttons
highlight each type of **function pattern** on the cleaned-up grid:

- the three **finder patterns** (the big squares in the corners)
- the **timing patterns** (the dotted lines between the finders)
- the **alignment patterns** (smaller squares in larger versions)
- the **format information**, the **dark module**, and on version 7 and up,
  the **version information**

The format information is the key to everything that follows. It's 15 bits,
stored twice: 2 bits for the error-correction level (L, M, Q, or H), 3 bits
for which of the 8 mask patterns was used, and 10 BCH error-correction bits
that protect the first 5. All 15 bits are XORed with a fixed pattern,
`101010000010010`, before they're placed in the code. The decoder reads
**both copies** and error-corrects them. A visual legend shows exactly which
module patterns mean which ECC level and mask. If a corner is damaged, you can
choose the ECC level and mask by hand, and every later step uses your choice.

### 3. Recover the data: from modules to codewords

- **Unmask.** QR codes XOR the data area with one of 8 mask patterns, which
  avoids big solid blocks and patterns that look like finders. An animation
  slides the mask over the code and then removes it, so you can see which
  modules get flipped.
- **Read the codewords.** Data is placed in a two-column zigzag that starts in
  the bottom-right corner and winds around the function patterns. You can
  recover one codeword (byte) at a time with **Next Codeword**, watching where
  each one comes from, or recover them all at once.
- **De-interleave.** Larger codes split their data into several blocks and
  interleave them, so a scratch or smudge damages a little of each block
  instead of wiping out one. The decoder puts the blocks back in order.
- **Decode the mode and size.** The first bits of the data say how it's
  encoded (numeric, alphanumeric, byte, or Kanji, with an optional ECI header
  for other character sets) and how many characters follow. Those header bits
  are outlined right in the codeword display, including the character count,
  which often spans two codewords.

### 4. Error correction: Reed–Solomon, one step at a time

This is the part I'm proudest of. Every QR code includes Reed–Solomon
error-correction codewords that can repair damage up to half their number in
each block. The decoder doesn't hide this behind a single "correct" call. Each
stage of the algorithm has its own button:

1. **Calculate Syndromes:** if all of them are zero, the block has no errors.
2. **Find Error Locations:** the extended Euclidean algorithm builds the
   error-locator polynomial, and a Chien search finds its roots, which are the
   positions of the bad codewords.
3. **Calculate Error Values:** the Forney algorithm works out what each bad
   codeword *should* have been.
4. **Apply Corrections**, then **Decode Message.**

Corrected codewords are **outlined on the QR code itself**, so you can see
exactly which damage was repaired. The recovered data and ECC bytes can be
copied out as hex. If a block has too many errors to fix, the decoder still
shows you what it *could* read, without correction.

I'm writing a series, [How QR Codes Work](/series/how-qr-codes-work/), that
walks through every one of these steps by hand on a single damaged code, with
the decoder alongside.

## What was hard

**Making each step understandable, not just correct.** A normal decoder only
has to produce the right answer. This one also has to *explain* it. For
example, a Chien search finds error positions by testing every possible
position. Rather than graphing the math, the decoder shows the result by
highlighting those codewords right on the QR code.

**Recovering from bad input.** Real QR codes are tilted, cropped, or
deliberately damaged. Handling that meant adding perspective correction from
four adjustable corners, reading and error-correcting both copies of the
format information, and letting the user override the ECC level, mask, and
data mode at any point. Then the later steps had to use those overrides
consistently.

**Getting the details of the standard right.** Version 7 and larger codes
add version-information blocks that the decoder has to skip over. The
character-count field changes length with both the mode and the version. ECI
headers move everything after them. Each of these only showed up when I
decoded codes that should have worked and didn't.

**Not reinventing the math.** The Galois-field arithmetic is adapted from
ZXing's well-tested Reed–Solomon implementation. My work was splitting it into
separate, visible steps and connecting each one to the QR code on screen.

## Result and what I learned

The decoder takes a QR code from a photo to a decoded message, and every
stage of the standard is visible along the way: the function patterns, format
information, mask, zigzag placement, block interleaving, the mode and count
header, and all of Reed–Solomon error correction. It works as a teaching tool
and as a way to recover data from damaged codes.

What I learned:

- **The QR standard, in depth:** from module placement down to the BCH and
  Reed–Solomon codes that protect it.
- **Finite-field math in practice:** syndromes, the error locator, Chien search,
  and Forney stopped being abstract once I could see each one change the code
  on screen.
- **Teaching tools need different design than production tools.** Slower,
  step-by-step processing that shows its work was the whole point here.
