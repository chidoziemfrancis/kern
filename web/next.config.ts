import type { NextConfig } from "next";

// GitHub Pages serves this project at /kern, so a production build needs the
// prefix. Set BASE_PATH="" when hosting it at the root of a domain.
const basePath =
  process.env.BASE_PATH ?? (process.env.NODE_ENV === "production" ? "/kern" : "");

const config: NextConfig = {
  output: "export",
  basePath,
  trailingSlash: true,
  images: { unoptimized: true },
  env: { NEXT_PUBLIC_BASE_PATH: basePath },
  turbopack: { root: import.meta.dirname },
};

export default config;
