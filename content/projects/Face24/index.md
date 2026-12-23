---
title: 'Face24: A Face in a QR Code'
date: 2026-12-19T14:30:27-06:00
draft: true
summary: "Neural image codecs that compress a face into 64, 128, or 256 bytes, small enough to fit in one QR code. The decoder runs in the browser and on ESP32 microcontrollers."
tags: [machine-learning, compression, embedded, web]
tech: [Python, PyTorch, MediaPipe, JavaScript, WebAssembly, C++, ESP32, PlatformIO]
repo: "https://github.com/Odyhibit/face24"
demo: "https://odyhibit.github.io/face24/web/"
cover:
  image: ""
  alt: ""
  hiddenInList: false
---

**Try it:** the [browser demo](https://odyhibit.github.io/face24/web/) encodes
your photo into a QR code and decodes it again without uploading anything.

## The problem

How small can a picture of a face get and still be recognizable? A normal
photo is tens or hundreds of kilobytes. One QR code holds a few hundred bytes
before it gets too dense to scan easily. I wanted to fit a face into
**64, 128, or 256 bytes**, so the whole image can be printed or shown on a
screen as a single QR code. Then any device with the decoder can read it back,
without a network connection.

Generic image formats don't do well at this size. So I trained small neural
codecs that only know about faces, and compared them against AVIF, one of the
best conventional image formats, at the same byte budget.

## How it works

### 1. Every face is framed the same way

![Face24 alignment example](alignment.gif)

The name comes from the framing. MediaPipe Face Landmarker finds the eyes,
nose, and mouth. Then a similarity transform rotates and scales the photo so
the **eye centers are exactly 24 pixels apart** at a fixed position. The
result is cropped to a 64×80 grayscale image. Because every face is lined up
the same way, the model doesn't spend any bytes on position, rotation, or
scale.

### 2. Each byte is a codebook entry

Each codec is a VQ-VAE with about 4 million parameters:

- A convolutional **encoder** turns the face into a small grid of feature
  vectors.
- A **vector quantizer** replaces each vector with the closest entry in a
  256-entry learned codebook. The index of that entry, 0–255, fits in exactly
  one byte.
- A convolutional **decoder** rebuilds the face from those codebook entries.

| Payload | Model | SSIM ↑ | LPIPS ↓ |
|---|---|---:|---:|
| 64 B | VQ-VAE, 8×8 grid | 0.838 | 0.056 |
| 128 B | VQ-VAE, 16×8 grid | 0.883 | 0.046 |
| 256 B | Residual VQ, 2 × 16×8 (coarse + detail) | 0.920 | 0.033 |

*Measured on the 7,557-image CelebA test split. Higher SSIM and lower LPIPS
are better.*

The models were trained on CelebA. Training combined four losses: pixel error,
extra weight on the eyes, nose, and mouth, LPIPS perceptual loss, and an
ArcFace identity loss. The identity loss pushes the reconstruction to still
look like *the same person*, not just a blurry average face. The 128-byte
model trained for 200 epochs, about 10 hours on a GPU.

The QR code holds only the raw codebook indices. There is no header, no
Base64, and no model ID. The decoder weights act as a shared secret that both
sides already have, and the decoder picks the right model from the payload
length. There's an
[interactive diagram of the model layers](https://odyhibit.github.io/face24/web/model-layers.html)
if you want to see the architecture in detail.

### 3. It runs in three places

- **Python app (Gradio):** the full-precision models, with side-by-side
  comparisons against AVIF and QR export and decode.
- **Static web page:** int8-quantized copies of all three models, 12 MB
  compared with 47 MB in float32. They run entirely in the browser, and the
  AVIF encoder is libavif compiled to WebAssembly. Their quality is within
  0.03 dB PSNR of the float models on 1,000 test faces.
- **Microcontrollers:** an M5Stack Core2 with a QR scanner module reads a
  printed or on-screen code, decodes the face, and sends the payload over
  ESP-NOW to a LilyGo T-Deck Plus, which decodes it too. There's no Wi-Fi
  network and no phone involved. I ported the decoder to C++ with int8
  weights and int16 activations.

| Decode time (64×80 face) | 64 B | 128 B | 256 B |
|---|---|---|---|
| Core2 (ESP32) | 8.4 s | 10.5 s | 10.5 s |
| T-Deck Plus (ESP32-S3, vector instructions) | 3.2 s | ~3.5 s | ~3.5 s |

## What was hard

**Making the AVIF comparison fair.** Comparing against a real codec only means
something if the rules are honest. AVIF gets the exact same 64×80 grayscale
pixels. At each budget it gets the *smallest frame that is at least as large*
as the neural payload, so AVIF never has fewer bytes. The quality search
doesn't assume that file size grows steadily with quality. At this tiny size,
about 280 bytes of every AVIF file is container overhead that's identical for
every face. I don't count that part, just as the neural side doesn't count
its codebook. That choice favors AVIF.

| PSNR on 1,000 test faces | 64 B | 128 B | 256 B |
|---|---:|---:|---:|
| Face24 (int8, browser) | 24.8 dB | 26.8 dB | 28.7 dB |
| AVIF, frame data only | 22.7 dB | 25.4 dB | 29.2 dB |
| Faces where Face24 scores higher | 99% | 92% | 27% |

The learned codecs win clearly at 64 and 128 bytes, where AVIF has almost
nothing to work with. At 256 bytes AVIF catches up and scores slightly higher
on PSNR. PSNR only measures pixel error, though, and Face24 was trained to keep
the person recognizable, so comparing the faces side by side in the demo tells
you more.

**Training data and real photos disagreed about where the eyes are.** The
models were trained on CelebA's hand-labeled eye centers, but uploaded photos
use eye positions estimated from MediaPipe's eye-corner landmarks. The two
didn't line up, so I fitted a small correction on 3,000 frontal CelebA images.
On 2,000 held-out images it cut the average vertical eye error from about
1.1 px to under 0.02 px. At 64×80, one pixel of misalignment is very visible.

**Three implementations had to produce the same results.** The same decoder
exists in PyTorch, JavaScript, and C++. Each port is checked against PyTorch
reference outputs: a self-test page in the browser, and a self-test firmware
build on both microcontrollers. Otherwise "it looks about right" would hide
real bugs.

**Fitting models on microcontrollers.** The Core2's ESP32 can only
memory-map about 4 MB of flash at a time, so it maps one 3.5 MB model at a
time from a dedicated partition. The T-Deck loads the selected model from its
SD card into PSRAM instead, and switches models only when the payload size
changes. Along the way I had to check that the QR module passes raw binary
bytes through untouched, including `0x00` and bytes above `0x7F`. I also found
that the Core2's pins in the example sketches were actually PSRAM pins, and
that a newer M5Unified release broke the QR library.

## Result and what I learned

Face24 works from start to finish: take a photo, get a QR code, and scan it on
a phone, in a browser, or on a microcontroller to get the face back. At the
smallest sizes, the learned codecs beat AVIF by 1.4–2.5 dB on a typical face.
At 256 bytes, the two are close.

What I took away from it:

- **A specialized model can beat a general-purpose codec by a lot at tiny
  sizes** when you control the domain, but that lead shrinks as the byte
  budget grows. Aligning every face the same way does a lot of the work
  before the model even runs.
- **Fair benchmarking is its own engineering problem.** Deciding what to count
  took about as much care as training the models.
- **Quantization and porting go much better with test vectors.** Exporting
  reference outputs from PyTorch and checking every port against them made
  the browser and ESP32 versions reliable.

**What's next:** I'm experimenting with a "foveated" 128-byte model that warps
the image before encoding, so more of the latent grid goes to the eyes, nose,
and mouth. It's compared against a control model fine-tuned with the same
budget, which shows whether the warp itself is what helps.

*Code is MIT licensed. The model weights were trained on CelebA, which is
licensed for non-commercial research only.*
