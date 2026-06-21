---
name: image-to-canva
description: Turn a reference image, screenshot, poster, flyer, or visual mockup into a Canva design by first recreating the image with image generation, optionally generating separate sticker/component assets, saving the results locally, and importing the final image into Canva. Use when the user says image-to-canva, image to Canva, tu-sheng-CANVA, reference image to Canva, recreate this image in Canva, make a Canva draft from this picture, or wants a highly similar Canva design based on a provided image.
---

# Image To Canva

## Workflow

Use this skill to make a Canva draft that visually follows a reference image more closely than Canva text prompting alone.

1. Inspect the user's reference image and identify the fixed structure: canvas ratio, frame, background, major blocks, illustrations, labels, icons, typography, colors, and CTA.
2. Rewrite the user's copy only when requested or when the copy must be shortened to fit. Preserve exact text when the user asks for an exact recreation or says to follow the image directly.
3. Generate bitmap assets with the built-in `image_gen` tool:
   - For complex designs, first generate a sticker/component sheet in the same style.
   - Then generate the full poster/mockup as a near 1:1 recreation using original assets and the required text.
4. Save the selected generated outputs into the current workspace, usually under `canva_poster_assets/`, with clear names such as `sally_poster_full.png` and `sally_sticker_sheet.png`.
5. Inspect the full generated image with `view_image`. Check layout similarity, text accuracy, readability, and obvious overlaps.
6. Import the full generated image into Canva with Canva `image-to-design`, not Canva `generate-design`, when the goal is visual replication.
7. Return the Canva edit link and the local asset paths. Explain that Canva's editability depends on its image-to-design layer recognition.

## Prompt Pattern

For the full poster generation, write a strict composition prompt:

```text
Create a vertical Chinese mobile poster that closely recreates the provided reference layout using original hand-drawn illustrations.
Canvas: <ratio and frame>
Top area: <header, title, illustration placement>
Middle area: <cards, speech bubble, icons, text>
Main section: <headline and list>
Bottom area: <CTA button>
Style: <palette, line weight, typography feel, sticker style>
Text: <verbatim text>
Constraints: match the reference composition nearly 1:1; no extra sections; no watermark; no text overlap.
```

For component sheets, use a flat chroma-key background only if separate cutouts may be useful later:

```text
Create a clean sticker sheet of separate cute elements matching the reference style on a perfectly flat solid #00ff00 chroma-key background. No text, no watermark, generous spacing.
```

## Canva Tool Choice

Use Canva `image-to-design` when the user wants the Canva result to look like the reference image.

Use Canva `generate-design` only when the user wants fresh design directions rather than a close visual recreation.

If the user needs individual elements to be fully editable and precisely positioned in Canva, be clear that the connector cannot manually drag every local PNG layer into Canva like a human designer. The most reliable automated path is full-image generation plus `image-to-design`; Canva may recover some editable layers, but not perfectly.

## Deliverable Format

In the final response, include:

- Canva edit link.
- Local path to the full generated image.
- Local path to the sticker/component sheet if created.
- A short note about what was preserved from the reference.
- Any remaining limitation, especially text editability after image-to-design import.
