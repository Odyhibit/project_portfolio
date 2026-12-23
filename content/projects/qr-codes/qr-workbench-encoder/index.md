---
title: 'QR Workbench: Hackable Encoder'
date: 2026-12-19
draft: true
weight: 2
summary: "A QR code encoder that lets you edit every layer: the raw bitstream, padding, error correction, version, and individual modules. Codes can stay scannable or be deliberately broken."
tags: [qr-codes, error-correction, javascript]
tech: [JavaScript, HTML Canvas, Reed–Solomon]
repo: "https://github.com/Odyhibit/QR_workbench"
demo: "https://odyhibit.github.io/QR_workbench/encoder.html"
cover:
  image: ""       # TODO: screenshot of the encoder, e.g. the bitstream view or the Module Delete editor
  alt: ""
  hiddenInList: false
---

**Try it:** the [encoder](https://odyhibit.github.io/QR_workbench/encoder.html)
runs in your browser.

*This is one half of QR Workbench. The other half is the
[step-by-step decoder](../qr-workbench-decoder/).*

## The problem

Normal QR libraries make all the decisions for you. They choose the smallest
version that fits, fill the leftover space with standard padding, compute the
error correction, choose a mask, and give you the finished image. That's
exactly what you want for everyday use, and exactly what gets in the way once
you want to experiment:

- What happens if the character count says 10 but there are 12 characters?
- Can I put my own message in the padding?
- What if I overwrite some of the error-correction bytes with text?
- How many modules can I erase before it stops scanning?

None of the libraries I tried would let me do those things, so I wrote my own
encoder that keeps every layer editable.

## How it works

### The normal path, made visible

The encoder follows the standard steps and shows each one:

1. **Data entry.** Plain text or a URL, or a structured type: contact card,
   phone, SMS, email, Wi-Fi, calendar event, or geographic location. A message
   analysis panel shows the length, any characters the selected mode can't
   encode, and how much of the chosen version's capacity is used.
2. **Encode the bitstream.** The text becomes a mode indicator, a character
   count, the data bits, a terminator, and padding bytes. If the text contains
   non-Latin characters, the encoder automatically adds an **ECI header** so
   it's read as UTF-8.
3. **Error correction.** The data is split into blocks, Reed–Solomon ECC is
   calculated for each block, and the blocks are interleaved.
4. **Place and mask.** Function patterns are drawn, data bits are placed in
   the zigzag order, and one of the 8 masks is applied. You choose the mask
   from a list that shows each one's formula, such as `(i+j) mod 3 = 0`.
   Finally the format and version information are written.

The output is a PNG, and there's also an ANSI/UTF-8 text version you can paste
into a terminal.

### The logical layer: edit the bits

- **The bitstream is editable.** The mode indicator, character count, data,
  terminator, and padding appear as separate fields of 0s and 1s, and you can
  change any of them directly. Change the mode, give a wrong length, or cut the
  terminator, and the encoder builds the code from your bits, with valid error
  correction.
- **Custom padding.** The unused space after the message is normally filled
  with the bytes `0xEC 0x11` repeated. You can replace them with your own hex
  bytes or ASCII text, or set them all to zero. The ECC is recalculated, so the
  code still scans normally while carrying extra hidden content.
- **ECC override.** You can write ASCII text straight into the
  error-correction bytes. Those bytes no longer match the data, so a scanner
  sees them as errors. Whether the code still scans depends on whether the
  damage stays within what the remaining ECC can correct.
- **Inflating the version.** You can choose *any* version large enough for the
  message, not just the smallest one. A bigger version means many more padding
  codewords, which gives room for custom content, and many more ECC codewords
  to absorb deliberate damage.

### The physical layer: edit the modules

- **Padding module editor.** This shows the QR grid with the data and ECC
  modules locked and grayed out, and lets you paint the padding modules black
  or white, with click-and-drag and rectangle selection. After every change,
  the ECC is recalculated so the code stays valid. Inflating the version gives
  you a much bigger canvas to draw on.
- **Module delete and modify.** You can click to delete a whole codeword (8
  modules) or toggle individual bits in one. Hovering shows which
  error-correction block each codeword belongs to. A legend tracks how much of
  each block's correction budget you've used: Reed–Solomon can fix up to half
  as many codewords as it has ECC codewords. The editor warns you before you
  go past that limit and make the code unreadable.
- **Size, shape, and color.** Modules can be drawn as squares, rounded
  squares, circles, or diamonds, at custom sizes and colors. Finder patterns
  can be styled too, and the quiet zone is adjustable.

## What was hard

**Keeping every layer in sync.** An edit in one place affects everything
below it. A changed bit in the bitstream changes the data bytes, which change
that block's ECC, which changes the interleaved order, which changes the
modules, and the mask has to be applied again on top. Every editor (the
bitstream, the padding text, the padding grid, the module deleter) had to go
through the same rebuild process without losing the user's other changes.

**Mapping each module back to its byte.** Painting padding modules or
deleting a codeword requires knowing exactly which byte, in which block, each
module belongs to, after interleaving and zigzag placement. Building that map
correctly across all 40 versions and four ECC levels took a lot of the work.
The bugs showed up in the larger versions. Starting at version 7, for
example, I had the rows and columns of the version-information area swapped.

**Allowing the "wrong" thing on purpose.** A normal encoder rejects invalid
input. This one has to *accept* it, such as a character count that doesn't
match or ECC bytes that don't match the data, while still building a
well-formed grid around it, so you can see how real scanners react.

## Result and what I learned

The encoder produces standard QR codes, but every step on the way is open to
editing: the bitstream, padding, error-correction bytes, version, mask, and
individual modules. Together with the decoder, it makes a closed loop. Break a
code in the encoder, then load it into the decoder and watch Reed–Solomon
find and repair the damage.

What I learned:

- **Error correction is a budget you can spend.** Once you know how many
  errors a block can absorb, you can spend that budget on purpose.
- **Padding is free space.** A QR code often has much more room than its
  message needs, and the standard doesn't care what goes in it.
- **Editable tools need a clear data flow.** Supporting edits at any layer
  only works if there's one authoritative rebuild path from bits to modules.

This encoder became the starting point for several later projects, including
steganography tools that hide data in QR codes and an artistic QR code
generator. They'll get their own write-ups soon.
