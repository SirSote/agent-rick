#!/usr/bin/env node
/**
 * AGENT RICK - Remotion Render Script
 * Renders rick-style explainer videos with animated captions
 *
 * Usage: node render.js --props props.json --output video.mp4 --duration 30
 */

const { bundle } = require("@remotion/bundler");
const { renderMedia, selectComposition } = require("@remotion/renderer");
const path = require("path");
const fs = require("fs");

async function render() {
  // Parse arguments
  const args = process.argv.slice(2);
  const propsIndex = args.indexOf("--props");
  const outputIndex = args.indexOf("--output");
  const durationIndex = args.indexOf("--duration");
  const compositionIndex = args.indexOf("--composition");
  const compositionId =
    compositionIndex !== -1 ? args[compositionIndex + 1] : "RickVideo";

  if (propsIndex === -1 || outputIndex === -1) {
    console.error("Usage: node render.js --props <file.json> --output <video.mp4> [--duration <seconds>]");
    process.exit(1);
  }

  const propsFile = path.resolve(args[propsIndex + 1]);
  const outputFile = path.resolve(args[outputIndex + 1]);
  const duration = durationIndex !== -1 ? parseFloat(args[durationIndex + 1]) : null;

  // Load props
  const props = JSON.parse(fs.readFileSync(propsFile, "utf-8"));

  console.log("Bundling Remotion project...");

  // Bundle the project
  const bundleLocation = await bundle({
    entryPoint: path.resolve(__dirname, "./src/index.ts"),
    webpackOverride: (config) => config,
  });

  console.log("Selecting composition...");

  // Calculate duration in frames
  const fps = 30;
  const durationInFrames = duration
    ? Math.ceil(duration * fps) + fps // Add 1 second buffer
    : 30 * 60; // Default 60 seconds

  // Get composition
  const composition = await selectComposition({
    serveUrl: bundleLocation,
    id: compositionId,
    inputProps: props,
  });

  // Override duration if provided
  composition.durationInFrames = durationInFrames;

  console.log(`Composition ${compositionId} ${composition.width}x${composition.height}`);
  console.log(`Props: ${props.words?.length || 0} words, ${props.scenes?.length || 0} scenes`);

  // One frame at a time. Default Remotion concurrency hammers all 16 threads
  // on the 3700X and overheats this box. Slow is the point.
  await renderMedia({
    composition,
    serveUrl: bundleLocation,
    codec: "h264",
    outputLocation: outputFile,
    inputProps: props,
    concurrency: 1,
    x264Preset: "medium",
    onProgress: ({ progress }) => {
      process.stdout.write(`\rProgress: ${Math.round(progress * 100)}%`);
    },
  });

  console.log(`\nVideo saved: ${outputFile}`);
}

render().catch((err) => {
  console.error("Render failed:", err);
  process.exit(1);
});
