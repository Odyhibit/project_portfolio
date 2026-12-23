---
title: QR Code Tools
date: 2026-12-19
draft: true
summary: "Tools I've built for taking QR codes apart, putting them back together, and bending the rules in between."
tags: [qr-codes]
---

I started learning how QR codes work by splitting them into two layers:

- **The physical layer:** the grid of modules (the black and white squares),
  finder patterns, timing patterns, alignment patterns, format and version
  information.
- **The logical layer:** the bits those modules carry, made up of the mode,
  character count, data, padding, and Reed–Solomon error correction.

The deeper I got, the more I wanted to do things that normal QR libraries
don't allow, so I wrote my own. **QR Workbench** is where that started. It has
a step-by-step decoder for learning and teaching, and an encoder that lets you
edit every layer. Several smaller projects have grown out of it since then,
including a couple of steganography tools and an artistic QR code generator.
Write-ups for those are coming.
