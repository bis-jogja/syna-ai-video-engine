# Remotion integration

Remotion is added as a React-based composition and rendering option alongside HyperFrames.

## License and cost

Remotion currently offers a Free License to individuals and teams of up to 3 people, including commercial use and automated renders, subject to its terms. It is source-available under Remotion's own license, not OSI open source. This setup assumes SYNA is operated by an eligible individual/small team. A larger for-profit organization may require a paid Company License.

Official license:
- https://www.remotion.dev/docs/license/pricing
- https://www.remotion.dev/docs/license/faq

## Install and preview

```bash
npm install
npm run remotion:studio
```

## Render a test MP4

```bash
npm run remotion:render
```

The composition is `src/remotion/index.jsx`, named `SynaHelloWorld`. The render output is `out/syna-preview.mp4`.

Remotion renders locally or on infrastructure you provide; it does not host the rendering service for you. The Docker image and actual render still need to be built and tested in a runtime.
