---
title: "How QR Codes Work, Part 1: Anatomy"
date: 2026-12-21
draft: true
series: ["How QR Codes Work"]
weight: 1
tags: [qr-codes]
summary: "A QR code has two layers: fixed patterns that help a scanner find and read the grid, and the data itself. This part maps out every region of a small QR code."
---

A phone reads a QR code in a fraction of a second, and it seems like magic. It
isn't. Every square in the code has a job, and once you know the jobs you can
decode a QR code by hand. That's what this series does, one step at a time.

## The example we'll use

Every part of this series uses the same QR code. It holds the text
`HELLO WORLD`, and it's the smallest kind of QR code there is: **version 1**,
a 21 × 21 grid. It uses error-correction level **M**, which means it can
recover from moderate damage.

![The example QR code, which holds HELLO WORLD](hello-world.png)

There's also a damaged copy. A smudge has wiped out a small patch near the
bottom-right corner:

![The same QR code with a smudge near the bottom-right corner](hello-world-smudged.png)

Over the next nine parts, we'll read that damaged code, find out exactly
which bytes the smudge broke, and fix them. If you want to follow along, save
both images and load them into my
[step-by-step decoder](https://odyhibit.github.io/QR_workbench/decoder.html),
which shows each stage on screen.

<!-- TODO: screenshot of the decoder's "1. Load Image" tab with the smudged example loaded -->

## Modules, not pixels

Each small square in a QR code is called a **module**. A module is either
dark or light, so each one can hold one bit. A version 1 code is 21 modules
wide. Each version after that adds 4 modules per side, up to version 40, which
is 177 × 177.

Not all of those modules hold data, though. A QR code has two layers:

- The **physical layer**: fixed patterns that are the same in every code of
  that size. They don't carry your message. They help a scanner find the code,
  work out its size and angle, and learn how to read the rest.
- The **logical layer**: the modules that are left over. They carry the actual
  message, plus extra bytes for error correction.

## A map of the code

Here's the example code with each region colored. The colors match the
**2. Mark Components** tab in my decoder. Each region has a dark and a light
shade, so you can still see every module's value:

![A version 1 QR code with each region colored: finder patterns with separators in green, timing patterns in blue, format information in red, the dark module in bright red, data in black and white, padding in dark and light gray, and error correction in brown and tan](anatomy.svg)

### Finder patterns

The three big squares in the corners are **finder patterns**. Each one is a
7 × 7 square: a dark ring, a light ring, then a dark 3 × 3 center. Along any
line through the middle, the widths of the dark and light parts come in the
ratio 1 : 1 : 3 : 1 : 1, whatever angle the line takes. That ratio is what a
scanner looks for first. There are three finders, and the fourth corner is
empty, so the scanner can also tell which way up the code is.

### Separators

Each finder has a one-module light border called a **separator**. It keeps
the finder from blending into the data next to it. The decoder marks it
together with its finder.

### Timing patterns

Between the finders run two lines of alternating dark and light modules: one
across row 6 and one down column 6 (counting from 0). These **timing patterns**
work like a ruler. Counting along them tells the scanner how many modules wide
the code is and where each column and row falls, even if the image is
stretched.

### Format information

The red strips next to the finders hold the **format information**: 15 bits
that say how the rest of the code was built. The data can't be read without
them, so they're stored twice. [Part 2](../qr-02-format-information/) covers
them.

### The dark module

One module beside the bottom-left finder is always dark. It's called the
**dark module**. It holds no information; it's just part of the fixed layout.

### Data and error correction

Everything else is the logical layer. In a version 1 code, that's 208
modules:

| Region | Modules |
|---|---:|
| Whole grid (21 × 21) | 441 |
| 3 finder patterns (7 × 7 each) | −147 |
| Separators | −45 |
| Timing patterns | −10 |
| Format information + dark module | −31 |
| **Left for data and error correction** | **208** |

208 modules is exactly 26 bytes. In QR codes, each byte is called a
**codeword**. This code has 16 data codewords and 10 **error-correction
codewords** (brown and tan). The data codewords hold two different things:

- **The message** (black and white): `HELLO WORLD` itself, plus a few bits
  that say how to read it.
- **Padding** (gray): the message doesn't fill all 16 data codewords, so the
  last 6 are filled with a fixed pattern. [Part 5](../qr-05-bitstream/)
  covers it.

Each of these three areas (the message, the padding, and the error
correction) can also be used to hide a second, secret message. That's a topic
for some later posts.

## Bigger codes add more patterns

Version 1 is the simplest layout. Larger versions add two more kinds of
function pattern:

- **Alignment patterns** (version 2 and up): smaller 5 × 5 squares spread
  across the code. They help the scanner follow a code that's printed on a
  curved surface or photographed at an angle.
- **Version information** (version 7 and up): two 6 × 3 blocks that store the
  version number, since a large code's size is hard to count reliably from a
  photo.

## The quiet zone

Finally, a QR code needs a blank border around it, called the **quiet zone**.
The standard asks for 4 modules. Without it, the scanner can't tell where the
finder patterns end and the background begins.

## What's next

The scanner has now found the grid and knows which modules are data. Before
it can read them, though, it needs to know two things: how much error
correction the code uses, and how the data was scrambled. Both are in the
format information, which is [Part 2](../qr-02-format-information/).
